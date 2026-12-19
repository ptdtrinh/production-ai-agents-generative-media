# Homework 3 — Batch Media Generation at Scale

**Course:** Production AI Agents for Generative Media — Module 3  
**Author:** Trinh Pham  
**Date:** December 19, 2026

## 1. Creative Idea

Homework 2 used an agent to generate and judge a handful of image candidates. This module moves from a few images to a full batch: 200 personalized illustration orders processed on Spot GPUs, with a deliberate interruption and recovery in the middle of the run.

The idea is a personalized storybook illustration for each child. Every order shows a child playing with the gift from their wishlist, drawn as a soft watercolor storybook scene.

The 200 orders come from the course file `examples/mediafactory/data/kids.csv`. Each row keeps its original ID, and the `wish`, `greeting` and `prompt` fields are filled in by `make_orders.py`.

## 2. Technical Configuration

| Parameter | Configuration |
|---|---|
| Operating system | Linux (local workstation) |
| Programming language | Python 3.13 |
| Environment manager | uv |
| Notebook environment | JupyterLab (local) |
| Infrastructure | Nebius AI Cloud, region eu-north1 |
| Execution method | Serverless Jobs |
| Worker image | docker.io/mnrozhkov/santa-worker:v0.1.0 |
| Image generation model | Sana (course Module 1 worker) |
| GPU | NVIDIA H100 (`gpu-h100-sxm`, preset `1gpu-16vcpu-200gb`) |
| GPU count per Job | 1 |
| Capacity type | Spot (`--preemptible --follows-spot-price`) |
| Job timeout | 1 hour |
| Worker steps | `--step text --step illustration` |
| Object storage | Nebius S3-compatible Object Storage |
| Image judge | google/gemma-3-27b-it on Nebius Token Factory |
| Agent framework | PydanticAI |
| Resource management | Nebius CLI |
| Storage management | AWS CLI |
| Orders | 200 |
| Group size | 25 orders per Job |

## 3. Generation and Evaluation Approach

The batch workflow consists of four parts:

- Order preparation: build 200 validated rows with a wish, a greeting and an illustration prompt.
- Batch generation: split the orders into groups and run each group as one Spot GPU Job.
- Interruption and recovery: cancel one Job partway, then resume with only the missing orders.
- Image judging and cost accounting: review every saved picture and add up GPU and review costs.

### 3.1. Order Preparation

`make_orders.py` reads the four base columns (`id`, `name`, `age`, `wishlist`) and adds three columns per row:

- `wish`: the first item on the child's wishlist.
- `greeting`: a short personal message naming the child and the gift.
- `prompt`: a watercolor storybook scene of the child playing with the gift, ending with "no text, no letters, no logos".

All 200 rows were validated with the course function `load_kids` before any GPU time was used.

### 3.2. Batch Generation

The 200 orders were split into eight groups of 25. Each group ran as one Serverless Job on a single Spot H100. The notebook writes a small CSV per group and injects it into the Job, and the worker saves `card.json` and `illustration.png` for each order to the bucket.

Only one Spot GPU was used, so the groups ran one at a time.

### 3.3. Interruption and Recovery

The first group (k01 to k25) was used for the interruption test, following the method from lesson 3.2:

1. Submit the group with the pausing worker, which stops after five pictures.
2. Cancel the Job and wait until it reports `CANCELLED`.
3. Record the saved pictures with their SHA-256 fingerprints.
4. Submit a replacement Job with only the 20 remaining orders.
5. Compare the replacement worker's drawn IDs with the saved list, and check that the original files are unchanged.

### 3.4. Automated Image Judging

Each saved picture was reviewed with the course function `review_picture` against a brief built from the order's prompt:

- Must show: a child using the gift.
- Must not show: lettering, signatures, logos or brand names.

The judge returns a structured PASS or RETRY verdict with reasons.

One adjustment was needed. The course judge configuration was rejected by the model with the error "Conversation roles must alternate user/assistant". The judge was rebuilt to send the same instructions and brief in a single user message, with the same model and the same JSON response schema.

## 4. Experimental Results

### 4.1. Batch Run

| Metric | Result |
|---|---:|
| Orders | 200 |
| Completed orders with a saved PNG | 200 |
| Jobs submitted | 9 |
| Jobs completed | 8 |
| Jobs cancelled on purpose | 1 |
| Peak parallel Jobs | 1 |
| GPU time per completed Job | 3.2 to 3.3 min |
| Wall time, first submission to last Job finished | 64.2 min |
| Final outcome | completed |

### 4.2. Interruption and Recovery

| Metric | Result |
|---|---:|
| Orders in the interrupted group | 25 |
| Pictures saved before cancellation | 5 (k01 to k05) |
| Orders sent to the replacement Job | 20 (k06 to k25) |
| Pictures drawn by the replacement Job | 20 |
| Previously saved pictures drawn again | 0 |
| Original fingerprints unchanged after recovery | Yes |

The replacement Job drew exactly the missing orders and did not touch the five pictures that were already saved.

### 4.3. Judge Evaluation

| Metric | Result |
|---|---:|
| Pictures reviewed | 199 |
| PASS verdicts | 19 |
| RETRY verdicts | 180 |
| Reviews that failed with an API error | 1 (k61) |
| Pass rate | 9.5% |
| Judge input tokens | 76,968 |
| Judge output tokens | 26,056 |

The two most common reasons for RETRY were:

- A signature in the bottom right corner of the picture (about 100 reviews). The watercolor storybook style tends to produce a painter's signature, which the brief forbids.
- The child looking much younger than the age stated in the prompt (at least 33 reviews), mostly for orders with ages from 11 to 18.

Both reasons describe real properties of the pictures, so the low pass rate is reported as measured.

### 4.4. Homework Answers

| Question | Description | Answer |
|---|---|---:|
| Q1 | Minutes from first Job submission to end of run | 64.2 |
| Q2 | Peak number of Spot Jobs running at once | 1 |
| Q3 | Estimated cost including recovery and reviews | $0.50 |
| Q4 | Previously saved pictures drawn again | 0 |

## 5. Cost Estimation

GPU cost was estimated from each Job's `started_at` and `finished_at` timestamps and the reference H100 Spot rate from lesson 3.3. Review cost was computed from the judge's token counts.

| Parameter | Value |
|---|---:|
| Reference hourly Spot GPU rate | $0.85 |
| GPU time, 8 completed Jobs | 26.0 min |
| GPU time, cancelled Job (upper bound) | 8.1 min |
| Total GPU time | 0.569 h |
| Estimated GPU cost | $0.4834 |
| Judge price, input | $0.10 per million tokens |
| Judge price, output | $0.30 per million tokens |
| Estimated review cost | $0.0155 |
| Estimated total cost | $0.50 |
| Estimated cost per saved picture | $0.0025 |
| Estimated cost per accepted picture | $0.026 |

The cost was calculated using:

`GPU Cost = Total GPU Time (hours) × Hourly Spot Rate`

`Review Cost = Input Tokens / 1,000,000 × $0.10 + Output Tokens / 1,000,000 × $0.30`

`Total Cost = GPU Cost + Review Cost`

The cancelled Job returned no start or finish timestamps, so its GPU time is counted as the whole period from its creation to the creation of the replacement Job. This slightly overestimates the cost.

The estimate excludes disk, storage and discounts. Actual cloud charges may differ depending on the Spot price at the time of the run.

## 6. Generated Illustrations

200 illustrations were generated, one per order, and stored in Object Storage together with each order's `card.json`.

Each picture shows a child playing with the gift from their wishlist, for example a telescope, a wooden train set, a robot kit, a paint set or a microscope, in a soft watercolor storybook style.

The run outputs, Job IDs and review results are recorded in the `hw3.ipynb` notebook and in `summary.json`.

## 7. Repository Contents

| File | Description |
|---|---|
| `hw3.ipynb` | The homework run with outputs |
| `make_orders.py` | Builds `kids_hw3.csv` from the course `kids.csv` |
| `kids_hw3.csv` | The 200 orders with wish, greeting and prompt |
| `summary.json` | The run summary |

The notebook imports the course code, so it runs from `03-batch-media-generation-at-scale/code/` inside the course repository.


## 8. Acknowledgements

This project was developed as part of the Production AI Agents for Generative Media course by DataTalks.Club and Nebius.

The implementation is based on the original course notebooks, supporting utilities, and evaluation fixtures.

Course repository: https://github.com/DataTalksClub/production-ai-agents-for-media-generation