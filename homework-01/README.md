# Homework 1 — A Little Reminder

**Course:** Production AI Agents for Generative Media — Module 1  
**Author:** Trinh Pham  
**Date:** December 3, 2026  

## 1. Creative Idea

My creative idea is to generate personalized encouragement cards for close friends who are experiencing work-related stress.

I chose this topic because I want to remind them to take care of their physical and mental health, manage stress, and maintain a healthy work-life balance. Through comforting illustrations and supportive messages, I hope these cards can remind them that life is about more than just work.

## 2. Technical Configuration

| Parameter | Configuration |
|---|---|
| Model | Efficient-Large-Model/Sana_1600M_1024px_diffusers |
| Infrastructure | Nebius AI Cloud |
| Execution method | Serverless Endpoint |
| GPU | NVIDIA L40S Intel |
| GPU count | 1 |
| CPU | 8 vCPUs |
| Memory | 32 GiB |
| Capacity type | Preemptible |
| Region | eu-north1 |
| Modality | Image |
| Random seed | 42 |
| Number of generated images | 10 |

## 3. Generation Approach

A common watercolor visual style was combined with ten different wellness-related scenes to maintain visual consistency throughout the illustration collection.

The illustrations cover the following themes:

- Rest
- Stress relief
- Physical exercise
- Healthy nutrition
- Sleep
- Work boundaries
- Personal hobbies
- Friendship
- Self-compassion
- Work-life balance

Each image was generated sequentially using the same model and random seed. Generation latency was recorded for each request.

## 4. Experimental Results

| Metric | Result |
|---|---:|
| Total generated images | 10 |
| Median generation time | 4.04 s |
| Mean generation time | 4.508 s |
| Minimum generation time | 3.48 s |
| Maximum generation time | 7.92 s |
| Total generation time | 45.08 s |
| Model loading time | 48.30 s |
| Total cold startup time | 180.93 s |
| Throughput | 13.31 images/min |

## 5. Cost Estimation

The production cost was estimated for generating 1,000 images using a single endpoint startup.

| Parameter | Value |
|---|---:|
| Estimated hourly GPU rate | $0.74 |
| Target number of images | 1,000 |
| Estimated execution time | 78.15 min |
| Estimated total cost | $0.9638 |
| Estimated cost per image | $0.000964 |

Generation times represent end-to-end request latency, including network communication and local image saving.

The cost estimation includes startup overhead but excludes additional storage charges, idle time, and potential interruptions.

## 6. Generated Illustrations

The ten generated illustrations are available in the `generated_images/` directory.

## 7. Conclusion

This experiment demonstrates how an open image generation model deployed on a cloud GPU can generate personalized wellness illustrations with relatively low latency and cost.

Reusing a running endpoint for multiple generation requests helps reduce startup overhead per asset and improves cost efficiency.

## 8. Future Improvements

- Generate personalized supportive messages using an LLM.
- Combine generated illustrations and text into complete greeting cards.
- Improve visual consistency across generated illustrations.
- Introduce automated image quality evaluation.
- Develop an AI agent for personalized wellness card generation.

## 9. Acknowledgements

This project was developed as part of the Production AI Agents for Generative Media course by DataTalks.Club and Nebius.

The implementation is based on the original course notebook and supporting utilities.

Course repository: https://github.com/DataTalksClub/production-ai-agents-for-media-generation