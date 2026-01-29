# Lab 5 Findings - Elaine Keung

- [Lab 5 Findings - Elaine Keung](#lab-5-findings---elaine-keung)
  - [Introduction](#introduction)
  - [Findings](#findings)
    - [Finding 1: Cache Rate = 0](#finding-1-cache-rate--0)
    - [Finding 2: Cache Rate = 0.2](#finding-2-cache-rate--02)
    - [Finding 3: Cache Rate = 0.5](#finding-3-cache-rate--05)
    - [Finding 4: Cache Rate = 0.8](#finding-4-cache-rate--08)
    - [Finding 5: Cache Rate = 1](#finding-5-cache-rate--1)
    - [Finding 6: Overall](#finding-6-overall)
  - [Conclusion](#conclusion)

---

## Introduction

In order to load test our application, we will send inputs to the bulk-predict endpoint using a script which ramps up to a target number of "users" over 1 minute, maintains for 5 minutes, and then ramps down. We will vary the cache rate and observe metrics from istio using Grafana. 

We will first run the simulation with a cache rate of 0, and increase it towards 1, while observing the dashboards for the application deployment and service. We can predict that with a higher cache rate, the P50, P90, and P99 request durations should all go down. This is an indication of the percentage of requests that are completed below that amount of time, so if the response is from the cache these times should decrease.

## Findings
The script was run with cache rates of 0, 0.2, 0.5, 0.8, and 1. With these changes we primarily expect to see a difference in the request duration, and we will also check the bytes sent/received by the Redis service. 

### Finding 1: Cache Rate = 0
Starting with a baseline of a cache rate of 0, observing the request duration, the peaks are as follows:
```
P50: 76.3ms
P90: 198ms
P99: 245ms
```
This serves as the baseline to which results from future cache rate changes will be compared to.
![Deployment dashboard when cache rate is set to 0](/0_app_dep.png)
![Service dashboard when cache rate is set to 0](/0_app_svc.png)


### Finding 2: Cache Rate = 0.2
After setting the cache rate to 0.2, we can already see a notable decrease in the P50 and P90 times, which were both cut to slightly over half, even with only 20% of requests being served from the cache. The P99, which would include edge cases that take a long time, also decreased, though not by as big of a margin. 
```
P50: 46.8ms
P90: 98.9ms
P99: 234ms
```
![Service dashboard when cache rate is set to 0.2](/0.2_app_svc.png)

### Finding 3: Cache Rate = 0.5

Setting the cache rate to 0.5, where 50% of requests would be served from the cache, we can see a more notable decrease in all three times, once again cutting each by about half, including the P99 time.
```
P50: 20ms
P90: 57.4ms
P99: 116ms
```
![Service dashboard when cache rate is set to 0.5](/0.5_app_svc.png)

### Finding 4: Cache Rate = 0.8
Further increasing the cache rate to 0.8, where 80% of requests would be served from the cache, we can see even more decrease in the times. The ratio of the three times, between the P50, P90, and P99 seem about equivalent to the previous cache rates, but all three have lowered again. The P90 and P99 have lowered dramatically, with the P90 lowering to single digits, and the P99 dropping down to about 20% of the time when the cache rate was 0.5. At this point, most of the requests are served from the cache (when possible).
```
P50: 3.81ms
P90: 8.71ms
P99: 20.6ms
```
![Service dashboard when cache rate is set to 0.8](/0.8_app_svc.png)

### Finding 5: Cache Rate = 1

Maximizing the cache rate at 1, where all requests would be served from the cache, the decrease in times has tapered, and the differences compared to the previous setting are much smaller. The P50 and P90 have decreased by tenths of a millisecond, while the P99 has decreased by about 6ms.
```
P50: 3.68ms
P90: 8.21ms
P99: 14.4ms
```
![Service dashboard when cache rate is set to 1](/1_app_svc.png)

### Finding 6: Overall

Comparing all of the experiments with an overall view, we can take a look at the application workload trend as the cache rate changed:

![Trend of deployment dashboards: request duration](/total_app_dep_1.png)

In this first image, we can see that the image request volume and TCP client traffic are about the same in all experiments, but as seen when looking at each experiment's metrics, the peaks of the P50/P90/P99 times drop with each change. Between a cache rate of 0 and 0.2, the P99 spike's change is not obvious, but the P90's line in yellow is not as visible given its decrease.

![Trend of deployment dashboards: number of requests](/total_app_dep_2.png)

In this second image, success rate, request size, and response size are consistent across all runs, which is expected, as none of these should change. The number of incoming requests is generally consistent, though interestingly, when the cache rate is higher the number of requests is also more consistent *within* the duration of the run, indicated by a smoother curve without sudden drops.

The application's service dashboard shows similar patterns and conclusions:
![Trend of service dashboard](/total_app_svc_1.png)
![Trend of service dashboard: secondary screenshot](/total_app_svc_2.png)


Briefly observing the dashboard for the Redis service, we can see that as the cache rate is increased, the TCP bytes sent graph also shows an increase:
![Trend of Redis service dashboard](/total_redis_svc_1.png)
![Trend of Redis service dashboard: secondary screenshot](/total_redis_svc_2.png)

## Conclusion

Based on the above findings, the most clear conclusion is that having any number of requests be served from the cache shortens the client request duration, with higher cache rates generally showing shorter times, though this ratio tapers at the higher end. Maximizing the cache rate at 1, however, may come with risks such as outdated data being returned, in scenarios such as if the model in the application were to change. Therefore, as shown in the experiments, a cache rate around 0.8 captures the low duration benefits similar to that of the maximum cache rate, and slightly helps with the outdated data issue.

[def]: #finding-1