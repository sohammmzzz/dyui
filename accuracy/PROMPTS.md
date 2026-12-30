# All 100 prompts

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

Most complex first. The table under each prompt shows how many of five tries each model got right. "What is checked" is the exact list of facts the script looks for.


## Charts

### chart-bar-01

> Make a bar chart of our bakery's loaves sold per day: Mon 42, Tue 51, Wed 38.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 2 | 2 | 5 | 3 | 1 | 3 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "bar"
  ],
  "labels": [
   "Mon",
   "Tue",
   "Wed"
  ],
  "series": [
   {
    "data": [
     42,
     51,
     38
    ]
   }
  ]
 }
]
```

</details>

### chart-bar-02

> Draw a bar chart of net profit per month, in dollars: Jan 1200, Feb -450, Mar 0, Apr 2300, May -800, Jun 950.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 3 | 5 | 2 | 0 | 2 | 1 | 0 | 4 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "bar"
  ],
  "labels": [
   "Jan",
   "Feb",
   "Mar",
   "Apr",
   "May",
   "Jun"
  ],
  "series": [
   {
    "data": [
     1200,
     -450,
     0,
     2300,
     -800,
     950
    ]
   }
  ],
  "unit": "$"
 }
]
```

</details>

### chart-bar-03

> I need a stacked bar chart of support tickets by week, split into Email, Chat and Phone.  
> Weeks: W1, W2, W3, W4, W5, W6, W7, W8  
> Email: 30, 28, 35, 40, 33, 29, 31, 36  
> Chat: 22, 25, 27, 30, 34, 38, 41, 45  
> Phone: 12, 10, 9, 0, 8, 7, 6, 5

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 2 | 5 | 3 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "bar"
  ],
  "labels": [
   "W1",
   "W2",
   "W3",
   "W4",
   "W5",
   "W6",
   "W7",
   "W8"
  ],
  "series": [
   {
    "name": "Email",
    "data": [
     30,
     28,
     35,
     40,
     33,
     29,
     31,
     36
    ]
   },
   {
    "name": "Chat",
    "data": [
     22,
     25,
     27,
     30,
     34,
     38,
     41,
     45
    ]
   },
   {
    "name": "Phone",
    "data": [
     12,
     10,
     9,
     0,
     8,
     7,
     6,
     5
    ]
   }
  ],
  "stacked": true
 }
]
```

</details>

### chart-bar-04

> Which of our three parcel-sorting machines is slowest? Show me visually so I can compare them side by side. Average time to sort one parcel in ms: North 184.5, Central 97.2, Harbor 241.8.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 3 | 2 | 1 | 0 | 4 | 0 | 3 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "bar"
  ],
  "labels": [
   "North",
   "Central",
   "Harbor"
  ],
  "series": [
   {
    "data": [
     184.5,
     97.2,
     241.8
    ]
   }
  ],
  "unit": "ms"
 }
]
```

</details>

### chart-line-01

> Plot a line chart of daily active users for my app Tidepool: Mon 310, Tue 345, Wed 298, Thu 402, Fri 455, Sat 390.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 4 | 5 | 5 | 3 | 3 | 2 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "line"
  ],
  "labels": [
   "Mon",
   "Tue",
   "Wed",
   "Thu",
   "Fri",
   "Sat"
  ],
  "series": [
   {
    "data": [
     310,
     345,
     298,
     402,
     455,
     390
    ]
   }
  ]
 }
]
```

</details>

### chart-line-02

> Line chart of average API latency in ms over 8 releases. We have no measurement for v5, so leave a gap there.  
> v1 220, v2 205, v3 190.5, v4 176, v5 (missing), v6 150, v7 148.5, v8 132

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 5 | 2 | 0 | 2 | 0 | 1 | 0 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "line"
  ],
  "labels": [
   "v1",
   "v2",
   "v3",
   "v4",
   "v5",
   "v6",
   "v7",
   "v8"
  ],
  "series": [
   {
    "data": [
     220,
     205,
     190.5,
     176,
     null,
     150,
     148.5,
     132
    ]
   }
  ],
  "unit": "ms"
 }
]
```

</details>

### chart-line-03

> Show a line chart comparing year-over-year growth in % for two products across 12 months.  
> Months: Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec  
> Basic: 2.1, 1.8, 0.5, -0.7, -1.2, 0, 1.4, 2.6, 3.0, 3.5, 4.1, 4.8  
> Premium: 5.0, 5.4, 6.1, 5.8, 4.9, 4.2, 3.8, 3.1, 2.0, 0.9, -0.3, -1.5

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 3 | 1 | 3 | 3 | 1 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "line"
  ],
  "labels": [
   "Jan",
   "Feb",
   "Mar",
   "Apr",
   "May",
   "Jun",
   "Jul",
   "Aug",
   "Sep",
   "Oct",
   "Nov",
   "Dec"
  ],
  "series": [
   {
    "name": "Basic",
    "data": [
     2.1,
     1.8,
     0.5,
     -0.7,
     -1.2,
     0,
     1.4,
     2.6,
     3.0,
     3.5,
     4.1,
     4.8
    ]
   },
   {
    "name": "Premium",
    "data": [
     5.0,
     5.4,
     6.1,
     5.8,
     4.9,
     4.2,
     3.8,
     3.1,
     2.0,
     0.9,
     -0.3,
     -1.5
    ]
   }
  ],
  "unit": "%"
 }
]
```

</details>

### chart-line-04

> How has our newsletter's subscriber count changed over the year so far? I want to see the trend at a glance. Jan 1500, Feb 1720, Mar 1690, Apr 2100, May 2480, Jun 2950.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 4 | 3 | 4 | 3 | 5 | 4 | 2 | 4 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "line",
   "area",
   "bar"
  ],
  "labels": [
   "Jan",
   "Feb",
   "Mar",
   "Apr",
   "May",
   "Jun"
  ],
  "series": [
   {
    "data": [
     1500,
     1720,
     1690,
     2100,
     2480,
     2950
    ]
   }
  ]
 }
]
```

</details>

### chart-area-01

> Make an area chart of water usage in litres at our greenhouse: Mon 120, Tue 135, Wed 110.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 1 | 3 | 5 | 5 | 2 | 3 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "area"
  ],
  "labels": [
   "Mon",
   "Tue",
   "Wed"
  ],
  "series": [
   {
    "data": [
     120,
     135,
     110
    ]
   }
  ]
 }
]
```

</details>

### chart-area-02

> Stacked area chart of site traffic by source for Jan, Feb, Mar, Apr, May and Jun.  
> Search: 400, 460, 520, 610, 640, 700  
> Social: 150, 180, 170, 240, 260, 310  
> Direct: 90, 95, 100, 120, 115, 130

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 3 | 4 | 5 | 1 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "area"
  ],
  "labels": [
   "Jan",
   "Feb",
   "Mar",
   "Apr",
   "May",
   "Jun"
  ],
  "series": [
   {
    "name": "Search",
    "data": [
     400,
     460,
     520,
     610,
     640,
     700
    ]
   },
   {
    "name": "Social",
    "data": [
     150,
     180,
     170,
     240,
     260,
     310
    ]
   },
   {
    "name": "Direct",
    "data": [
     90,
     95,
     100,
     120,
     115,
     130
    ]
   }
  ],
  "stacked": true
 }
]
```

</details>

### chart-area-03

> Area chart of server CPU load in % every two hours: 00:00 12.5, 02:00 9, 04:00 7.5, 06:00 18, 08:00 46, 10:00 63.5, 12:00 71, 14:00 68, 16:00 74.5, 18:00 52, 20:00 33, 22:00 21.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 1 | 5 | 3 | 2 | 2 | 1 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "area"
  ],
  "labels": [
   "00:00",
   "02:00",
   "04:00",
   "06:00",
   "08:00",
   "10:00",
   "12:00",
   "14:00",
   "16:00",
   "18:00",
   "20:00",
   "22:00"
  ],
  "series": [
   {
    "data": [
     12.5,
     9,
     7.5,
     18,
     46,
     63.5,
     71,
     68,
     74.5,
     52,
     33,
     21
    ]
   }
  ],
  "unit": "%"
 }
]
```

</details>

### chart-area-04

> Show how the total money raised by our shelter fundraiser built up week by week, so the growing volume is obvious. Running totals in dollars: Week 1 800, Week 2 2100, Week 3 3400, Week 4 5200, Week 5 6900, Week 6 9500, Week 7 11200, Week 8 14800.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2 | 2 | 2 | 0 | 1 | 1 | 2 | 0 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "area",
   "line",
   "bar"
  ],
  "labels": [
   "Week 1",
   "Week 2",
   "Week 3",
   "Week 4",
   "Week 5",
   "Week 6",
   "Week 7",
   "Week 8"
  ],
  "series": [
   {
    "data": [
     800,
     2100,
     3400,
     5200,
     6900,
     9500,
     11200,
     14800
    ]
   }
  ],
  "unit": "$"
 }
]
```

</details>

### chart-pie-01

> Pie chart of how members get to our climbing gym: Bike 45, Bus 30, Walk 25.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 4 | 4 | 5 | 4 | 4 | 3 | 3 | 3 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "pie"
  ],
  "labels": [
   "Bike",
   "Bus",
   "Walk"
  ],
  "series": [
   {
    "data": [
     45,
     30,
     25
    ]
   }
  ]
 }
]
```

</details>

### chart-pie-02

> Give me a pie chart of the event budget, amounts in dollars: Venue 3200, Catering 2450, Printing 380, Travel 1100, Speakers 1500, Other 270.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0 | 5 | 5 | 3 | 1 | 3 | 1 | 0 | 3 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "pie"
  ],
  "labels": [
   "Venue",
   "Catering",
   "Printing",
   "Travel",
   "Speakers",
   "Other"
  ],
  "series": [
   {
    "data": [
     3200,
     2450,
     380,
     1100,
     1500,
     270
    ]
   }
  ],
  "unit": "$"
 }
]
```

</details>

### chart-pie-03

> Pie chart of disk usage by folder, in percent: photos 34.5%, video 28%, music 11.5%, documents 9%, apps 7.5%, mail 4.5%, backups 3%, temp 2%.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 3 | 1 | 4 | 3 | 2 | 1 | 4 | 2 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "pie"
  ],
  "labels": [
   "photos",
   "video",
   "music",
   "documents",
   "apps",
   "mail",
   "backups",
   "temp"
  ],
  "series": [
   {
    "data": [
     34.5,
     28,
     11.5,
     9,
     7.5,
     4.5,
     3,
     2
    ]
   }
  ],
  "unit": "%"
 }
]
```

</details>

### chart-pie-04

> I want to see at a glance what share of the whole each flavor took in last weekend's ice cream sales: Vanilla 140, Mango 95, Pistachio 60.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 5 | 2 | 2 | 4 | 1 | 1 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "pie",
   "donut",
   "bar"
  ],
  "labels": [
   "Vanilla",
   "Mango",
   "Pistachio"
  ],
  "series": [
   {
    "data": [
     140,
     95,
     60
    ]
   }
  ]
 }
]
```

</details>

### chart-donut-01

> Donut chart of task status on the Lantern project: Done 18, In progress 7, Blocked 2.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 0 | 2 | 5 | 4 | 3 | 5 | 2 | 4 | 2 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "donut"
  ],
  "labels": [
   "Done",
   "In progress",
   "Blocked"
  ],
  "series": [
   {
    "data": [
     18,
     7,
     2
    ]
   }
  ]
 }
]
```

</details>

### chart-donut-02

> Please draw a donut chart of the energy mix in our building, in %: Solar 41.5, Grid 33, Wind 14.5, Battery 8, Diesel 3.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 1 | 5 | 3 | 0 | 1 | 3 | 5 | 3 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "donut"
  ],
  "labels": [
   "Solar",
   "Grid",
   "Wind",
   "Battery",
   "Diesel"
  ],
  "series": [
   {
    "data": [
     41.5,
     33,
     14.5,
     8,
     3
    ]
   }
  ],
  "unit": "%"
 }
]
```

</details>

### chart-donut-03

> Donut chart of monthly household spending in dollars: Rent 1450, Food 520, Transport 180, Utilities 210, Health 95, Fun 160, Savings 400, Gifts 45.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 5 | 4 | 1 | 2 | 0 | 1 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "donut"
  ],
  "labels": [
   "Rent",
   "Food",
   "Transport",
   "Utilities",
   "Health",
   "Fun",
   "Savings",
   "Gifts"
  ],
  "series": [
   {
    "data": [
     1450,
     520,
     180,
     210,
     95,
     160,
     400,
     45
    ]
   }
  ],
  "unit": "$"
 }
]
```

</details>

### chart-donut-04

> Our 6 volunteer teams split all the hours logged this month. Show how the total divides between them: Kitchen 120, Garden 85, Front desk 60, Drivers 74, Repairs 33, Outreach 48.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 4 | 1 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "donut",
   "pie",
   "bar"
  ],
  "labels": [
   "Kitchen",
   "Garden",
   "Front desk",
   "Drivers",
   "Repairs",
   "Outreach"
  ],
  "series": [
   {
    "data": [
     120,
     85,
     60,
     74,
     33,
     48
    ]
   }
  ]
 }
]
```

</details>

### chart-scatter-01

> Scatter plot of tree age in years (x) against height in metres (y): (2, 1.5), (5, 3.2), (9, 6).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 1 | 1 | 5 | 0 | 3 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "scatter"
  ],
  "series": [
   {
    "data": [
     [
      2,
      1.5
     ],
     [
      5,
      3.2
     ],
     [
      9,
      6
     ]
    ]
   }
  ]
 }
]
```

</details>

### chart-scatter-02

> Is there a relationship between hours studied and quiz score? Plot it for me. Each pair is (hours, score): (1, 52), (2, 55), (3, 61), (4, 66), (5, 64), (6, 75), (7, 81), (8, 88).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | 0 | 1 | 0 | 2 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "scatter"
  ],
  "series": [
   {
    "data": [
     [
      1,
      52
     ],
     [
      2,
      55
     ],
     [
      3,
      61
     ],
     [
      4,
      66
     ],
     [
      5,
      64
     ],
     [
      6,
      75
     ],
     [
      7,
      81
     ],
     [
      8,
      88
     ]
    ]
   }
  ]
 }
]
```

</details>

### chart-scatter-03

> Scatter chart with two groups of parcels, each point is (weight in kg, delivery days).  
> Air: (0.5, 1), (1.2, 2), (2.8, 2), (3.5, 1), (5, 3), (7.5, 2)  
> Ground: (1, 4), (2.2, 5), (4, 4), (6.3, 6), (8, 7), (9.5, 6)

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 0 | 0 | 5 | 0 | 4 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "scatter"
  ],
  "series": [
   {
    "name": "Air",
    "data": [
     [
      0.5,
      1
     ],
     [
      1.2,
      2
     ],
     [
      2.8,
      2
     ],
     [
      3.5,
      1
     ],
     [
      5,
      3
     ],
     [
      7.5,
      2
     ]
    ]
   },
   {
    "name": "Ground",
    "data": [
     [
      1,
      4
     ],
     [
      2.2,
      5
     ],
     [
      4,
      4
     ],
     [
      6.3,
      6
     ],
     [
      8,
      7
     ],
     [
      9.5,
      6
     ]
    ]
   }
  ]
 }
]
```

</details>

### chart-scatter-04

> Scatter plot of outside temperature (x, °C) against heating cost per day (y, dollars). Points as (x, y): (-8, 14.2), (-5, 13), (-2, 11.5), (0, 10.8), (3, 8.9), (6, 7.4), (8, 6), (11, 4.1), (13, 3.3), (15, 1.9), (18, 0.5), (21, 0).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 3 | 3 | 4 | 0 | 1 | 0 | 3 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "chart",
  "kind": [
   "scatter"
  ],
  "series": [
   {
    "data": [
     [
      -8,
      14.2
     ],
     [
      -5,
      13
     ],
     [
      -2,
      11.5
     ],
     [
      0,
      10.8
     ],
     [
      3,
      8.9
     ],
     [
      6,
      7.4
     ],
     [
      8,
      6
     ],
     [
      11,
      4.1
     ],
     [
      13,
      3.3
     ],
     [
      15,
      1.9
     ],
     [
      18,
      0.5
     ],
     [
      21,
      0
     ]
    ]
   }
  ]
 }
]
```

</details>


## Several components in one reply

### multi-01

> Build me a dashboard card titled "Shop today". Inside it put a row of headline stats (Orders 320, Returns 12) and under them a bar chart of orders by day: Mon 90, Tue 120, Wed 110.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 2 | 2 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": "Shop today",
  "children": [
   {
    "ui": "stats",
    "items": [
     {
      "label": "Orders",
      "value": 320
     },
     {
      "label": "Returns",
      "value": 12
     }
    ]
   },
   {
    "ui": "chart",
    "kind": [
     "bar"
    ],
    "labels": [
     "Mon",
     "Tue",
     "Wed"
    ],
    "series": [
     {
      "data": [
       90,
       120,
       110
      ]
     }
    ]
   }
  ]
 }
]
```

</details>

### multi-02

> Help me compare our hosting plans. First a table with columns Plan, Price, Storage GB: Seed 5, 10; Sprout 12, 100; Grove 30, 1000. Then a bar chart of the price per plan. Finish with quick replies "Pick Seed", "Pick Sprout" and "Pick Grove".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "table",
  "columns": [
   "Plan",
   "Price",
   "Storage GB"
  ],
  "rows": [
   [
    "Seed",
    5,
    10
   ],
   [
    "Sprout",
    12,
    100
   ],
   [
    "Grove",
    30,
    1000
   ]
  ]
 },
 {
  "ui": "chart",
  "kind": [
   "bar"
  ],
  "labels": [
   "Seed",
   "Sprout",
   "Grove"
  ],
  "series": [
   {
    "data": [
     5,
     12,
     30
    ]
   }
  ]
 },
 {
  "ui": "quick_replies",
  "options": [
   "Pick Seed",
   "Pick Sprout",
   "Pick Grove"
  ]
 }
]
```

</details>

### multi-03

> Lay out my weekend trip as a timeline: Fri - Arrive in Port Ellery, Sat - Lighthouse walk, Sun - Train home. After that give me a booking form with two required fields, Name and Email, and a submit button that says Reserve.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 2 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "timeline",
  "items": [
   {
    "title": {
     "contains": [
      "Port Ellery"
     ]
    },
    "time": {
     "contains": [
      "Fri"
     ]
    }
   },
   {
    "title": {
     "contains": [
      "Lighthouse"
     ]
    },
    "time": {
     "contains": [
      "Sat"
     ]
    }
   },
   {
    "title": {
     "contains": [
      "Train"
     ]
    },
    "time": {
     "contains": [
      "Sun"
     ]
    }
   }
  ]
 },
 {
  "ui": "form",
  "fields": [
   {
    "label": {
     "contains": [
      "name"
     ]
    },
    "required": true
   },
   {
    "label": {
     "contains": [
      "email"
     ]
    },
    "type": "email",
    "required": true
   }
  ],
  "submit_label": "Reserve"
 }
]
```

</details>

### multi-04

> Show the museum's daily visitor counts in two tabs. The tab "Trend" has a line chart and the tab "Numbers" has a table with columns Month, Visitors. Data: Jan 20, Feb 26, Mar 31, Apr 29.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 1 | 2 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "tabs",
  "tabs": [
   {
    "label": "Trend",
    "children": [
     {
      "ui": "chart",
      "kind": [
       "line"
      ],
      "labels": [
       "Jan",
       "Feb",
       "Mar",
       "Apr"
      ],
      "series": [
       {
        "data": [
         20,
         26,
         31,
         29
        ]
       }
      ]
     }
    ]
   },
   {
    "label": "Numbers",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Month",
       "Visitors"
      ],
      "rows": [
       [
        "Jan",
        20
       ],
       [
        "Feb",
        26
       ],
       [
        "Mar",
        31
       ],
       [
        "Apr",
        29
       ]
      ]
     }
    ]
   }
  ]
 }
]
```

</details>

### multi-05

> Make a 3-column grid with one card per support desk, titled "Oslo desk", "Cairo desk" and "Lima desk". Each card holds a single stat labeled "Open tickets": Oslo 14, Cairo 9, Lima 21.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 3 | 4 | 0 | 1 | 2 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "grid",
  "columns": 3,
  "children": [
   {
    "ui": "card",
    "title": "Oslo desk",
    "children": [
     {
      "ui": "stat",
      "label": "Open tickets",
      "value": 14
     }
    ]
   },
   {
    "ui": "card",
    "title": "Cairo desk",
    "children": [
     {
      "ui": "stat",
      "label": "Open tickets",
      "value": 9
     }
    ]
   },
   {
    "ui": "card",
    "title": "Lima desk",
    "children": [
     {
      "ui": "stat",
      "label": "Open tickets",
      "value": 21
     }
    ]
   }
  ]
 }
]
```

</details>

### multi-06

> Invoice INV-204 is 6 days overdue. Show a warning callout saying so, then the details as key-value pairs (Invoice: INV-204, Amount: $480, Due date: 3 May), then two buttons: "Pay now" and "Ask for extension".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 2 | 2 | 2 | 2 | 0 | 4 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "callout",
  "level": "warning",
  "text": {
   "contains": [
    "overdue"
   ]
  }
 },
 {
  "ui": "keyvalue",
  "items": [
   {
    "key": "Invoice",
    "value": "INV-204"
   },
   {
    "key": "Amount",
    "value": {
     "contains": [
      "480"
     ]
    }
   },
   {
    "key": "Due date",
    "value": {
     "contains": [
      "May"
     ]
    }
   }
  ]
 },
 {
  "ui": "buttons",
  "items": [
   {
    "label": "Pay now"
   },
   {
    "label": "Ask for extension"
   }
  ]
 }
]
```

</details>

### multi-07

> Give me a status update on the deploy. A checklist plan: Back up database (done), Run migration (in progress), Restart workers (not started). Then a progress bar at 40%. Then a bash code block with the command being run: make migrate

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "plan",
  "items": [
   {
    "title": {
     "contains": [
      "Back up"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "migration"
     ]
    },
    "status": "active"
   },
   {
    "title": {
     "contains": [
      "Restart"
     ]
    },
    "status": "pending"
   }
  ]
 },
 {
  "ui": "progress",
  "value": 40
 },
 {
  "ui": "code",
  "code": {
   "contains": [
    "make migrate"
   ]
  },
  "language": "bash"
 }
]
```

</details>

### multi-08

> Put our menu in an accordion with sections "Starters" and "Mains", each containing a table with columns Dish, Price. Starters: Leek soup 7, Flatbread 6. Mains: Mushroom pie 16, Bean stew 14. Below the accordion, ask me to rate the menu out of 5 stars.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "accordion",
  "items": [
   {
    "title": "Starters",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Dish",
       "Price"
      ],
      "rows": [
       [
        "Leek soup",
        7
       ],
       [
        "Flatbread",
        6
       ]
      ]
     }
    ]
   },
   {
    "title": "Mains",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Dish",
       "Price"
      ],
      "rows": [
       [
        "Mushroom pie",
        16
       ],
       [
        "Bean stew",
        14
       ]
      ]
     }
    ]
   }
  ]
 },
 {
  "ui": "rating",
  "max": 5
 }
]
```

</details>

### multi-09

> In a card titled "Storage", show a stacked bar chart of disk space per site in %, with series Used and Free: North 70/30, South 45/55, East 88/12 (used/free). Then, outside the card, ask me to confirm: "Move files from East to South?"

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": "Storage",
  "children": [
   {
    "ui": "chart",
    "kind": [
     "bar"
    ],
    "labels": [
     "North",
     "South",
     "East"
    ],
    "stacked": true,
    "series": [
     {
      "name": "Used",
      "data": [
       70,
       45,
       88
      ]
     },
     {
      "name": "Free",
      "data": [
       30,
       55,
       12
      ]
     }
    ],
    "unit": "%"
   }
  ]
 },
 {
  "ui": "confirm",
  "title": {
   "contains": [
    "East",
    "South"
   ]
  }
 }
]
```

</details>

### multi-10

> Show my reading dashboard. First a row of stats: Books read 23, Pages 7410, Day streak 16. Then a list of my two unread books with the author as subtitle: "The Salt Orchard" by R. Vale and "Night Ferry" by M. Osei. Then a multiple-choice question asking which one I should read next.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 0 | 1 | 1 | 2 | 0 | 2 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "stats",
  "items": [
   {
    "label": "Books read",
    "value": 23
   },
   {
    "label": "Pages",
    "value": 7410
   },
   {
    "label": "Day streak",
    "value": 16
   }
  ]
 },
 {
  "ui": "list",
  "items": [
   {
    "title": "The Salt Orchard",
    "subtitle": {
     "contains": [
      "Vale"
     ]
    }
   },
   {
    "title": "Night Ferry",
    "subtitle": {
     "contains": [
      "Osei"
     ]
    }
   }
  ]
 },
 {
  "ui": "choice",
  "options": [
   "The Salt Orchard",
   "Night Ferry"
  ]
 }
]
```

</details>

### multi-11

> Make a campaign view with two tabs. "Totals": a 2-column grid of two stats, Raised $8200 and Donors 146. "Schedule": a timeline of Kickoff (2 Sep, done), Fun run (20 Sep, in progress) and Gala (15 Oct, upcoming). Under the tabs add a button labeled "Donate".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 3 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "tabs",
  "tabs": [
   {
    "label": "Totals",
    "children": [
     {
      "ui": "grid",
      "columns": 2,
      "children": [
       {
        "ui": "stat",
        "label": "Raised",
        "value": "8200"
       },
       {
        "ui": "stat",
        "label": "Donors",
        "value": 146
       }
      ]
     }
    ]
   },
   {
    "label": "Schedule",
    "children": [
     {
      "ui": "timeline",
      "items": [
       {
        "title": {
         "contains": [
          "Kickoff"
         ]
        },
        "time": {
         "contains": [
          "Sep",
          "2"
         ]
        },
        "status": "done"
       },
       {
        "title": {
         "contains": [
          "Fun run"
         ]
        },
        "time": {
         "contains": [
          "Sep",
          "20"
         ]
        },
        "status": "active"
       },
       {
        "title": {
         "contains": [
          "Gala"
         ]
        },
        "time": {
         "contains": [
          "Oct",
          "15"
         ]
        },
        "status": "pending"
       }
      ]
     }
    ]
   }
  ]
 },
 {
  "ui": "buttons",
  "items": [
   {
    "label": "Donate"
   }
  ]
 }
]
```

</details>


## Complex components

### complex-form-01

> I need a contact form with three required fields: Name, Email, and Message (a multi-line box).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 3 | 4 | 1 | 5 | 0 | 0 | 3 | 1 | 3 | 4 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "form",
  "fields": [
   {
    "label": {
     "contains": [
      "name"
     ]
    },
    "required": true
   },
   {
    "label": {
     "contains": [
      "email"
     ]
    },
    "type": "email",
    "required": true
   },
   {
    "label": {
     "contains": [
      "message"
     ]
    },
    "type": "textarea",
    "required": true
   }
  ]
 }
]
```

</details>

### complex-form-02

> Make a form titled "Pottery class signup" with: Full name (text, required), Session date (date picker, required), Apron size (dropdown: Small, Medium, Large), and a checkbox "Bring own clay". The submit button should say "Sign me up".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 3 | 5 | 3 | 1 | 2 | 0 | 1 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "form",
  "title": "Pottery class signup",
  "submit_label": "Sign me up",
  "fields": [
   {
    "label": {
     "contains": [
      "name"
     ]
    },
    "type": "text",
    "required": true
   },
   {
    "label": {
     "contains": [
      "date"
     ]
    },
    "type": "date",
    "required": true
   },
   {
    "label": {
     "contains": [
      "size"
     ]
    },
    "type": "select",
    "options": [
     "Small",
     "Medium",
     "Large"
    ]
   },
   {
    "label": {
     "contains": [
      "clay"
     ]
    },
    "type": "checkbox"
   }
  ]
 }
]
```

</details>

### complex-form-03

> Create a dinner reservation form. Fields in this order: Guest name (required), Phone number (plain text), Party size (number from 1 to 12), Date (required), Time, Dietary needs (pick several of: Vegan, Vegetarian, Gluten-free, None), Seating (radio buttons: Indoor, Patio), and Spice level (a slider from 0 to 5).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 3 | 0 | 3 | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "form",
  "fields": [
   {
    "label": {
     "contains": [
      "name"
     ]
    },
    "type": "text",
    "required": true
   },
   {
    "label": {
     "contains": [
      "phone"
     ]
    },
    "type": "text"
   },
   {
    "label": {
     "contains": [
      "party"
     ]
    },
    "type": "number",
    "min": 1,
    "max": 12
   },
   {
    "label": {
     "contains": [
      "date"
     ]
    },
    "type": "date",
    "required": true
   },
   {
    "label": {
     "contains": [
      "time"
     ]
    },
    "type": "time"
   },
   {
    "label": {
     "contains": [
      "diet"
     ]
    },
    "type": "multiselect",
    "options": [
     "Vegan",
     "Vegetarian",
     "Gluten-free",
     "None"
    ]
   },
   {
    "label": {
     "contains": [
      "seat"
     ]
    },
    "type": "radio",
    "options": [
     "Indoor",
     "Patio"
    ]
   },
   {
    "label": {
     "contains": [
      "spice"
     ]
    },
    "type": "slider",
    "min": 0,
    "max": 5
   }
  ]
 }
]
```

</details>

### complex-card-01

> Show a card titled "Maple Loft" with the subtitle "2 rooms, top floor" and a short paragraph of text inside saying it has a balcony and allows pets.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 5 | 2 | 3 | 1 | 5 | 2 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": "Maple Loft",
  "subtitle": "2 rooms, top floor",
  "children": [
   {
    "ui": "markdown",
    "text": {
     "contains": [
      "balcony",
      "pet"
     ]
    }
   }
  ]
 }
]
```

</details>

### complex-card-02

> Make a card for the flight "Harbor Air HA-214" with a badge reading "Cheapest", a stat inside it labeled "Fare" with value $129, and two action buttons on the card: "Book" and "Save for later".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 2 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": {
   "contains": [
    "HA-214"
   ]
  },
  "badge": "Cheapest",
  "children": [
   {
    "ui": "stat",
    "label": "Fare",
    "value": "129"
   }
  ],
  "actions": [
   {
    "label": "Book"
   },
   {
    "label": "Save for later"
   }
  ]
 }
]
```

</details>

### complex-card-03

> Build a card titled "Sprint 9" containing, in order: key-value pairs (Owner: Priya, Priority: High), a progress bar at 65%, and a warning callout that says the design review is late. Give the card one button, "Open board".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 0 | 1 | 3 | 0 | 4 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": "Sprint 9",
  "children": [
   {
    "ui": "keyvalue",
    "items": [
     {
      "key": "Owner",
      "value": "Priya"
     },
     {
      "key": "Priority",
      "value": "High"
     }
    ]
   },
   {
    "ui": "progress",
    "value": 65
   },
   {
    "ui": "callout",
    "level": "warning",
    "text": {
     "contains": [
      "review"
     ]
    }
   }
  ],
  "actions": [
   {
    "label": "Open board"
   }
  ]
 }
]
```

</details>

### complex-tabs-01

> Show two tabs, "Ingredients" and "Method", each holding a short paragraph of text. Ingredients: flour, eggs and milk. Method: whisk, rest, then fry.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 1 | 5 | 2 | 0 | 0 | 1 | 3 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "tabs",
  "tabs": [
   {
    "label": "Ingredients",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "flour",
        "egg",
        "milk"
       ]
      }
     }
    ]
   },
   {
    "label": "Method",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "whisk",
        "fry"
       ]
      }
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-tabs-02

> Make tabs for our rental shop. "About": a paragraph of text saying we rent outdoor gear. "Prices": a table with columns Item, Price (Tent 12, Kayak 30, Stove 5). "Rules": an info callout saying returns are due by 6 pm.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "tabs",
  "tabs": [
   {
    "label": "About",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "gear"
       ]
      }
     }
    ]
   },
   {
    "label": "Prices",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Item",
       "Price"
      ],
      "rows": [
       [
        "Tent",
        12
       ],
       [
        "Kayak",
        30
       ],
       [
        "Stove",
        5
       ]
      ]
     }
    ]
   },
   {
    "label": "Rules",
    "children": [
     {
      "ui": "callout",
      "level": "info",
      "text": {
       "contains": [
        "6"
       ]
      }
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-tabs-03

> Put the garden conference in four tabs: "Day 1", "Day 2", "Day 3" and "Venue". The day tabs each have a table with columns Time, Talk. Day 1: 09:00 Opening, 10:30 Soil health. Day 2: 09:30 Seed saving, 11:00 Composting. Day 3: 09:00 Pollinators, 12:00 Closing. Venue has key-value pairs Hall: Fern Room, Floor: 2.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 2 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "tabs",
  "tabs": [
   {
    "label": "Day 1",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Time",
       "Talk"
      ],
      "rows": [
       [
        "09:00",
        "Opening"
       ],
       [
        "10:30",
        "Soil health"
       ]
      ]
     }
    ]
   },
   {
    "label": "Day 2",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Time",
       "Talk"
      ],
      "rows": [
       [
        "09:30",
        "Seed saving"
       ],
       [
        "11:00",
        "Composting"
       ]
      ]
     }
    ]
   },
   {
    "label": "Day 3",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Time",
       "Talk"
      ],
      "rows": [
       [
        "09:00",
        "Pollinators"
       ],
       [
        "12:00",
        "Closing"
       ]
      ]
     }
    ]
   },
   {
    "label": "Venue",
    "children": [
     {
      "ui": "keyvalue",
      "items": [
       {
        "key": "Hall",
        "value": "Fern Room"
       },
       {
        "key": "Floor",
        "value": 2
       }
      ]
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-accordion-01

> Give me an FAQ as an accordion with two sections. "Can I cancel?" - answer: yes, free up to 48 hours before. "Do you ship abroad?" - answer: only within Europe.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 3 | 4 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "accordion",
  "items": [
   {
    "title": {
     "contains": [
      "cancel"
     ]
    },
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "48"
       ]
      }
     }
    ]
   },
   {
    "title": {
     "contains": [
      "abroad"
     ]
    },
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "Europe"
       ]
      }
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-accordion-02

> Turn this guest guide into an accordion with one section per topic, using the topic as the section title. Wi-Fi: the network is CedarGuest. Parking: use lot B behind the house. Check-out: leave by 11:00. Recycling: glass goes in the green bin.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 4 | 5 | 1 | 1 | 0 | 1 | 0 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "accordion",
  "items": [
   {
    "title": "Wi-Fi",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "CedarGuest"
       ]
      }
     }
    ]
   },
   {
    "title": "Parking",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "lot B"
       ]
      }
     }
    ]
   },
   {
    "title": "Check-out",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "11"
       ]
      }
     }
    ]
   },
   {
    "title": "Recycling",
    "children": [
     {
      "ui": "markdown",
      "text": {
       "contains": [
        "green"
       ]
      }
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-accordion-03

> Make an accordion for the Lumo lamp manual with three sections. "Specifications": a table with columns Spec, Value (Weight 1.2 kg, Battery 14 h). "Safety": an error-level callout saying never submerge the charger. "Firmware": a bash code block with the command lumo update --force

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 2 | 0 | 0 | 1 | 0 | 0 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "accordion",
  "items": [
   {
    "title": "Specifications",
    "children": [
     {
      "ui": "table",
      "columns": [
       "Spec",
       "Value"
      ],
      "rows": [
       [
        "Weight",
        "1.2 kg"
       ],
       [
        "Battery",
        "14 h"
       ]
      ]
     }
    ]
   },
   {
    "title": "Safety",
    "children": [
     {
      "ui": "callout",
      "level": "error",
      "text": {
       "contains": [
        "charger"
       ]
      }
     }
    ]
   },
   {
    "title": "Firmware",
    "children": [
     {
      "ui": "code",
      "code": {
       "contains": [
        "lumo update --force"
       ]
      }
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-grid-01

> Show two stats side by side in a 2-column grid: Bikes out 17, Bikes free 8.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 2 | 2 | 1 | 1 | 1 | 0 | 0 | 1 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "grid",
  "columns": 2,
  "children": [
   {
    "ui": "stat",
    "label": "Bikes out",
    "value": 17
   },
   {
    "ui": "stat",
    "label": "Bikes free",
    "value": 8
   }
  ]
 }
]
```

</details>

### complex-grid-02

> Lay out my six plants as a 3-column grid of cards, plant name as title and care note as subtitle: Basil - Water daily; Cactus - Water monthly; Fern - Mist often; Aloe - Water biweekly; Ivy - Water weekly; Orchid - Soak weekly.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 3 | 1 | 1 | 0 | 5 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "grid",
  "columns": 3,
  "children": [
   {
    "ui": "card",
    "title": "Basil",
    "subtitle": "Water daily"
   },
   {
    "ui": "card",
    "title": "Cactus",
    "subtitle": "Water monthly"
   },
   {
    "ui": "card",
    "title": "Fern",
    "subtitle": "Mist often"
   },
   {
    "ui": "card",
    "title": "Aloe",
    "subtitle": "Water biweekly"
   },
   {
    "ui": "card",
    "title": "Ivy",
    "subtitle": "Water weekly"
   },
   {
    "ui": "card",
    "title": "Orchid",
    "subtitle": "Soak weekly"
   }
  ]
 }
]
```

</details>

### complex-grid-03

> Make a 4-column grid with, in order: a stat Temperature 21.5 °C, a stat Humidity 48%, a progress bar labeled Battery at 72%, and a success callout saying all sensors are online.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 3 | 0 | 1 | 2 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "grid",
  "columns": 4,
  "children": [
   {
    "ui": "stat",
    "label": "Temperature",
    "value": "21.5"
   },
   {
    "ui": "stat",
    "label": "Humidity",
    "value": "48"
   },
   {
    "ui": "progress",
    "value": 72,
    "label": "Battery"
   },
   {
    "ui": "callout",
    "level": "success",
    "text": {
     "contains": [
      "online"
     ]
    }
   }
  ]
 }
]
```

</details>

### complex-carousel-01

> Show a carousel of three cards, one for each lunch spot: Ramen Koi, Green Spoon, Taco Verde.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0 | 2 | 2 | 0 | 2 | 1 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "carousel",
  "children": [
   {
    "ui": "card",
    "title": "Ramen Koi"
   },
   {
    "ui": "card",
    "title": "Green Spoon"
   },
   {
    "ui": "card",
    "title": "Taco Verde"
   }
  ]
 }
]
```

</details>

### complex-carousel-02

> Make a swipeable carousel of hiking trail cards, trail name as title and the details as subtitle: Ridge Loop (7 km, moderate), Otter Creek (3 km, easy), Summit Trail (12 km, hard), Meadow Walk (2 km, easy).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 0 | 1 | 3 | 3 | 1 | 2 | 2 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "carousel",
  "children": [
   {
    "ui": "card",
    "title": "Ridge Loop",
    "subtitle": {
     "contains": [
      "7 km"
     ]
    }
   },
   {
    "ui": "card",
    "title": "Otter Creek",
    "subtitle": {
     "contains": [
      "3 km"
     ]
    }
   },
   {
    "ui": "card",
    "title": "Summit Trail",
    "subtitle": {
     "contains": [
      "12 km"
     ]
    }
   },
   {
    "ui": "card",
    "title": "Meadow Walk",
    "subtitle": {
     "contains": [
      "2 km"
     ]
    }
   }
  ]
 }
]
```

</details>

### complex-carousel-03

> Build a product carousel. Each card has the name as title, a badge, the given image, a stat labeled "Price", and a button "Add to cart".  
> 1. Aster chair, $89, badge New, https://example.com/aster.jpg  
> 2. Birch chair, $120, badge Sale, https://example.com/birch.jpg  
> 3. Cove chair, $75, badge Popular, https://example.com/cove.jpg

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "carousel",
  "children": [
   {
    "ui": "card",
    "title": "Aster chair",
    "badge": "New",
    "image": "https://example.com/aster.jpg",
    "children": [
     {
      "ui": "stat",
      "label": "Price",
      "value": "89"
     }
    ],
    "actions": [
     {
      "label": "Add to cart"
     }
    ]
   },
   {
    "ui": "card",
    "title": "Birch chair",
    "badge": "Sale",
    "image": "https://example.com/birch.jpg",
    "children": [
     {
      "ui": "stat",
      "label": "Price",
      "value": "120"
     }
    ],
    "actions": [
     {
      "label": "Add to cart"
     }
    ]
   },
   {
    "ui": "card",
    "title": "Cove chair",
    "badge": "Popular",
    "image": "https://example.com/cove.jpg",
    "children": [
     {
      "ui": "stat",
      "label": "Price",
      "value": "75"
     }
    ],
    "actions": [
     {
      "label": "Add to cart"
     }
    ]
   }
  ]
 }
]
```

</details>

### complex-table-01

> Put this in a table with columns Name, Team, Score: Ada, Red, 91; Bo, Blue, 84; Cy, Red, 77.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 4 | 5 | 4 | 3 | 0 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "table",
  "columns": [
   "Name",
   "Team",
   "Score"
  ],
  "rows": [
   [
    "Ada",
    "Red",
    91
   ],
   [
    "Bo",
    "Blue",
    84
   ],
   [
    "Cy",
    "Red",
    77
   ]
  ]
 }
]
```

</details>

### complex-table-02

> Make a table with the caption "Weekend forecast" and columns City, Low C, High C, Rain mm, Sky.  
> Varn: -4, 2, 0, Clear  
> Mistholm: 1, 6, 12.5, Rain  
> Osk: -9, -1, 3.2, Snow  
> Pellin: 4, 11, 0, Sunny  
> Drusa: 0, 5, 7, Fog  
> Quill: -2, 3, 1.5, Cloudy

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 5 | 5 | 2 | 4 | 3 | 3 | 0 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "table",
  "columns": [
   "City",
   "Low C",
   "High C",
   "Rain mm",
   "Sky"
  ],
  "rows": [
   [
    "Varn",
    -4,
    2,
    0,
    "Clear"
   ],
   [
    "Mistholm",
    1,
    6,
    12.5,
    "Rain"
   ],
   [
    "Osk",
    -9,
    -1,
    3.2,
    "Snow"
   ],
   [
    "Pellin",
    4,
    11,
    0,
    "Sunny"
   ],
   [
    "Drusa",
    0,
    5,
    7,
    "Fog"
   ],
   [
    "Quill",
    -2,
    3,
    1.5,
    "Cloudy"
   ]
  ],
  "caption": "Weekend forecast"
 }
]
```

</details>

### complex-table-03

> Format this stock list as a table with columns SKU, Item, Stock, Reorder at, Supplier, Status:  
> A-101, Hinge, 340, 100, Kestrel, OK  
> A-102, Bracket, 45, 60, Kestrel, Low  
> B-210, Dowel, 0, 200, Pinewright, Out  
> B-215, Glue, 18, 15, Adhera, OK  
> C-330, Screw M4, 1200, 500, Boltry, OK  
> C-331, Screw M6, 410, 500, Boltry, Low  
> D-404, Varnish, 9, 10, Glossa, Low  
> D-409, Sandpaper, 75, 50, Glossa, OK

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 2 | 3 | 5 | 5 | 4 | 0 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "table",
  "columns": [
   "SKU",
   "Item",
   "Stock",
   "Reorder at",
   "Supplier",
   "Status"
  ],
  "rows": [
   [
    "A-101",
    "Hinge",
    340,
    100,
    "Kestrel",
    "OK"
   ],
   [
    "A-102",
    "Bracket",
    45,
    60,
    "Kestrel",
    "Low"
   ],
   [
    "B-210",
    "Dowel",
    0,
    200,
    "Pinewright",
    "Out"
   ],
   [
    "B-215",
    "Glue",
    18,
    15,
    "Adhera",
    "OK"
   ],
   [
    "C-330",
    "Screw M4",
    1200,
    500,
    "Boltry",
    "OK"
   ],
   [
    "C-331",
    "Screw M6",
    410,
    500,
    "Boltry",
    "Low"
   ],
   [
    "D-404",
    "Varnish",
    9,
    10,
    "Glossa",
    "Low"
   ],
   [
    "D-409",
    "Sandpaper",
    75,
    50,
    "Glossa",
    "OK"
   ]
  ]
 }
]
```

</details>

### complex-stats-01

> Show these as a row of headline stats: Visitors 540, Signups 37, Refunds 2.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 3 | 2 | 4 | 5 | 2 | 5 | 3 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "stats",
  "items": [
   {
    "label": "Visitors",
    "value": 540
   },
   {
    "label": "Signups",
    "value": 37
   },
   {
    "label": "Refunds",
    "value": 2
   }
  ]
 }
]
```

</details>

### complex-stats-02

> Give me headline stats for this week versus last: Revenue $8.4k, up +12%; Churn 2.1%, down -0.4%; Avg response 320 ms, down -35 ms; Seats 58, unchanged.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 0 | 4 | 4 | 1 | 2 | 0 | 3 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "stats",
  "items": [
   {
    "label": "Revenue",
    "value": "8.4k",
    "delta": {
     "contains": [
      "12"
     ]
    },
    "trend": "up"
   },
   {
    "label": "Churn",
    "value": "2.1",
    "delta": {
     "contains": [
      "0.4"
     ]
    },
    "trend": "down"
   },
   {
    "label": "Avg response",
    "value": "320",
    "delta": {
     "contains": [
      "35"
     ]
    },
    "trend": "down"
   },
   {
    "label": "Seats",
    "value": 58
   }
  ]
 }
]
```

</details>

### complex-stats-03

> Show my health summary as a row of stats, each with its change: Steps 8450 (+600), Sleep hours 6.5 (-0.5), Resting HR 61 (-2), Water L 1.8 (+0.3), Active min 42 (+7), Weight kg 70.4 (-0.6).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 3 | 1 | 0 | 3 | 2 | 0 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "stats",
  "items": [
   {
    "label": "Steps",
    "value": "8450",
    "delta": {
     "contains": [
      "600"
     ]
    },
    "trend": "up"
   },
   {
    "label": "Sleep hours",
    "value": "6.5",
    "delta": {
     "contains": [
      "0.5"
     ]
    },
    "trend": "down"
   },
   {
    "label": "Resting HR",
    "value": "61",
    "delta": {
     "contains": [
      "2"
     ]
    },
    "trend": "down"
   },
   {
    "label": "Water L",
    "value": "1.8",
    "delta": {
     "contains": [
      "0.3"
     ]
    },
    "trend": "up"
   },
   {
    "label": "Active min",
    "value": "42",
    "delta": {
     "contains": [
      "7"
     ]
    },
    "trend": "up"
   },
   {
    "label": "Weight kg",
    "value": "70.4",
    "delta": {
     "contains": [
      "0.6"
     ]
    },
    "trend": "down"
   }
  ]
 }
]
```

</details>

### complex-plan-01

> Show my tax to-do as a checklist plan: Collect receipts is done, Fill tax form is in progress, Submit is still to do.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 2 | 5 | 5 | 5 | 0 | 2 | 0 | 2 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "plan",
  "items": [
   {
    "title": {
     "contains": [
      "receipts"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "tax form"
     ]
    },
    "status": "active"
   },
   {
    "title": {
     "contains": [
      "Submit"
     ]
    },
    "status": "pending"
   }
  ]
 }
]
```

</details>

### complex-plan-02

> Display the agent's plan titled "Bug hunt": 1. Check the logs (done) 2. Reproduce the bug (done) 3. Patch the parser (failed) 4. Write a test (skipped) 5. Open pull request (running) 6. Notify support (pending).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 0 | 5 | 5 | 0 | 0 | 3 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "plan",
  "items": [
   {
    "title": {
     "contains": [
      "logs"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "Reproduce"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "parser"
     ]
    },
    "status": "error"
   },
   {
    "title": {
     "contains": [
      "test"
     ]
    },
    "status": "skipped"
   },
   {
    "title": {
     "contains": [
      "pull request"
     ]
    },
    "status": "active"
   },
   {
    "title": {
     "contains": [
      "Notify"
     ]
    },
    "status": "pending"
   }
  ],
  "title": "Bug hunt"
 }
]
```

</details>

### complex-plan-03

> Make a checklist plan for the meetup, in this order. Done: Book venue, Fix date, Send invites, Hire caterer. In progress: Pick music. Not started: Rent chairs, Print badges, Draft slides, Rehearse talk, Collect feedback.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 1 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "plan",
  "items": [
   {
    "title": {
     "contains": [
      "venue"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "date"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "invit"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "caterer"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "music"
     ]
    },
    "status": "active"
   },
   {
    "title": {
     "contains": [
      "chairs"
     ]
    },
    "status": "pending"
   },
   {
    "title": {
     "contains": [
      "badges"
     ]
    },
    "status": "pending"
   },
   {
    "title": {
     "contains": [
      "slides"
     ]
    },
    "status": "pending"
   },
   {
    "title": {
     "contains": [
      "rehears"
     ]
    },
    "status": "pending"
   },
   {
    "title": {
     "contains": [
      "feedback"
     ]
    },
    "status": "pending"
   }
  ]
 }
]
```

</details>

### complex-timeline-01

> Show a timeline of my parcel: Ordered on Monday, Shipped on Tuesday, Delivered on Thursday.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 5 | 2 | 5 | 5 | 2 | 0 | 3 | 1 | 1 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "timeline",
  "items": [
   {
    "title": {
     "contains": [
      "Order"
     ]
    },
    "time": {
     "contains": [
      "Mon"
     ]
    }
   },
   {
    "title": {
     "contains": [
      "Shipped"
     ]
    },
    "time": {
     "contains": [
      "Tue"
     ]
    }
   },
   {
    "title": {
     "contains": [
      "Delivered"
     ]
    },
    "time": {
     "contains": [
      "Thu"
     ]
    }
   }
  ]
 }
]
```

</details>

### complex-timeline-02

> Timeline for the release: Design approved (3 Mar, done), Beta build (17 Mar, done), User testing (1 Apr, in progress), Launch (22 Apr, upcoming).

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 4 | 0 | 3 | 4 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "timeline",
  "items": [
   {
    "title": {
     "contains": [
      "Design approved"
     ]
    },
    "time": {
     "contains": [
      "3",
      "Mar"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "Beta build"
     ]
    },
    "time": {
     "contains": [
      "17",
      "Mar"
     ]
    },
    "status": "done"
   },
   {
    "title": {
     "contains": [
      "User testing"
     ]
    },
    "time": {
     "contains": [
      "1",
      "Apr"
     ]
    },
    "status": "active"
   },
   {
    "title": {
     "contains": [
      "Launch"
     ]
    },
    "time": {
     "contains": [
      "22",
      "Apr"
     ]
    },
    "status": "pending"
   }
  ]
 }
]
```

</details>

### complex-timeline-03

> Tell our coffee company's history as a timeline, with the year as the time, the milestone as the title and the note as the description.  
> 2011 - Founded: began in a garage  
> 2013 - First shop: opened on Alder Street  
> 2015 - Online store: shipping to 4 countries  
> 2017 - Roastery: moved to the docks  
> 2019 - Second shop: in the old station  
> 2021 - Co-op: staff became owners  
> 2023 - Farm partner: direct beans from the hills  
> 2025 - Cafe school: first 20 students

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 2 | 0 | 3 | 2 | 2 | 0 | 2 | 0 | 1 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "timeline",
  "items": [
   {
    "title": "Founded",
    "time": "2011",
    "text": {
     "contains": [
      "garage"
     ]
    }
   },
   {
    "title": "First shop",
    "time": "2013",
    "text": {
     "contains": [
      "Alder"
     ]
    }
   },
   {
    "title": "Online store",
    "time": "2015",
    "text": {
     "contains": [
      "4"
     ]
    }
   },
   {
    "title": "Roastery",
    "time": "2017",
    "text": {
     "contains": [
      "docks"
     ]
    }
   },
   {
    "title": "Second shop",
    "time": "2019",
    "text": {
     "contains": [
      "station"
     ]
    }
   },
   {
    "title": "Co-op",
    "time": "2021",
    "text": {
     "contains": [
      "owners"
     ]
    }
   },
   {
    "title": "Farm partner",
    "time": "2023",
    "text": {
     "contains": [
      "hills"
     ]
    }
   },
   {
    "title": "Cafe school",
    "time": "2025",
    "text": {
     "contains": [
      "20"
     ]
    }
   }
  ]
 }
]
```

</details>


## Other components

### simple-markdown-01

> Put a card titled "House rules" on screen with formatted text inside: no smoking, quiet after 10 pm, and shoes off at the door.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 4 | 2 | 3 | 3 | 1 | 2 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "card",
  "title": "House rules",
  "children": [
   {
    "ui": "markdown",
    "text": {
     "contains": [
      "smoking",
      "10",
      "shoes"
     ]
    }
   }
  ]
 }
]
```

</details>

### simple-callout-01

> Flag this to me as a warning callout: the parking garage closes at 9 pm tonight.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 3 | 5 | 4 | 5 | 4 | 3 | 0 | 5 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "callout",
  "level": "warning",
  "text": {
   "contains": [
    "garage",
    "9"
   ]
  }
 }
]
```

</details>

### simple-code-01

> Show me a Python code block that defines a function called double which returns its argument x times 2.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 1 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "code",
  "language": "python",
  "code": {
   "contains": [
    "def double",
    "return",
    "2"
   ]
  }
 }
]
```

</details>

### simple-quote-01

> Display this as a quote attributed to Tamsin Orrel: "A small garden, kept well, feeds more than a large one forgotten."

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 0 | 0 | 4 | 4 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "quote",
  "text": {
   "contains": [
    "small garden",
    "forgotten"
   ]
  },
  "author": {
   "contains": [
    "Tamsin Orrel"
   ]
  }
 }
]
```

</details>

### simple-sources-01

> List my sources as citations: "Compost basics" at https://example.com/compost and "Worm bin guide" at https://example.com/worms

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 4 | 5 | 3 | 4 | 1 | 1 | 1 | 3 | 2 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "sources",
  "items": [
   {
    "title": "Compost basics",
    "url": "https://example.com/compost"
   },
   {
    "title": "Worm bin guide",
    "url": "https://example.com/worms"
   }
  ]
 }
]
```

</details>

### simple-badges-01

> Show three badges for this dish: Vegan in green, Spicy in red, New in blue.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 0 | 5 | 0 | 2 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "badges",
  "items": [
   {
    "label": "Vegan",
    "color": "green"
   },
   {
    "label": "Spicy",
    "color": "red"
   },
   {
    "label": "New",
    "color": "blue"
   }
  ]
 }
]
```

</details>

### simple-divider-01

> Add a horizontal divider labeled "Older messages".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 4 | 1 | 0 | 3 | 5 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "divider",
  "label": "Older messages"
 }
]
```

</details>

### simple-stat-01

> Show a single stat: monthly downloads are 9320, up +8% from last month.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "stat",
  "label": {
   "contains": [
    "download"
   ]
  },
  "value": "9320",
  "delta": {
   "contains": [
    "8"
   ]
  },
  "trend": "up"
 }
]
```

</details>

### simple-keyvalue-01

> Show these details as key-value pairs: Order: B-77, Status: Packed, Courier: Swiftleaf.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 0 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "keyvalue",
  "items": [
   {
    "key": "Order",
    "value": "B-77"
   },
   {
    "key": "Status",
    "value": "Packed"
   },
   {
    "key": "Courier",
    "value": "Swiftleaf"
   }
  ]
 }
]
```

</details>

### simple-progress-01

> Show a progress bar labeled "Profile setup" at 80%.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 3 | 4 | 5 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "progress",
  "value": 80,
  "label": "Profile setup"
 }
]
```

</details>

### simple-json-01

> Show this API response as a JSON tree viewer: id is 7, name is "probe", tags are a and b, active is true. Use the keys id, name, tags, active.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 5 | 3 | 3 | 0 | 3 | 4 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "json",
  "data": {
   "id": 7,
   "name": "probe",
   "tags": [
    "a",
    "b"
   ],
   "active": true
  }
 }
]
```

</details>

### simple-image-01

> Show the image at https://example.com/harbor.jpg with the caption "Harbor at dawn".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 4 | 1 | 1 | 5 | 4 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "image",
  "src": "https://example.com/harbor.jpg",
  "caption": "Harbor at dawn"
 }
]
```

</details>

### simple-gallery-01

> Show a photo gallery of these, in order: https://example.com/kitchen.jpg, https://example.com/bedroom.jpg, https://example.com/garden.jpg

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 1 | 5 | 5 | 5 | 0 | 2 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "gallery",
  "images": [
   {
    "src": "https://example.com/kitchen.jpg"
   },
   {
    "src": "https://example.com/bedroom.jpg"
   },
   {
    "src": "https://example.com/garden.jpg"
   }
  ]
 }
]
```

</details>

### simple-video-01

> Embed the video https://example.com/knots.mp4 with the caption "Tying a bowline".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 5 | 0 | 2 | 4 | 5 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "video",
  "src": "https://example.com/knots.mp4",
  "caption": "Tying a bowline"
 }
]
```

</details>

### simple-audio-01

> Give me an audio player for https://example.com/ep4.mp3, titled "Episode 4: Tide Pools".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 5 | 5 | 5 | 5 | 1 | 1 | 5 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "audio",
  "src": "https://example.com/ep4.mp3",
  "title": {
   "contains": [
    "Tide Pools"
   ]
  }
 }
]
```

</details>

### simple-file-01

> Offer a file download named minutes.pdf, located at https://example.com/files/minutes.pdf

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 5 | 5 | 5 | 5 | 0 | 4 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "file",
  "name": "minutes.pdf",
  "url": "https://example.com/files/minutes.pdf"
 }
]
```

</details>

### simple-link_preview-01

> Show a link preview for https://example.com/seed-swap with the title "Spring seed swap" and the description "Bring seeds, take seeds."

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 0 | 4 | 3 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "link_preview",
  "url": "https://example.com/seed-swap",
  "title": "Spring seed swap",
  "description": {
   "contains": [
    "seeds"
   ]
  }
 }
]
```

</details>

### simple-buttons-01

> Give me two buttons: "Approve" and "Reject".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 5 | 5 | 5 | 3 | 5 | 5 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "buttons",
  "items": [
   {
    "label": "Approve"
   },
   {
    "label": "Reject"
   }
  ]
 }
]
```

</details>

### simple-quick_replies-01

> Offer me these quick replies to tap: "Show cheaper ones", "Only direct flights", "Change dates".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 0 | 0 | 4 | 4 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "quick_replies",
  "options": [
   "Show cheaper ones",
   "Only direct flights",
   "Change dates"
  ]
 }
]
```

</details>

### simple-choice-01

> Ask me which pizza toppings I want, letting me pick more than one: Olives, Basil, Chili, Feta. Also let me type something else.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 3 | 4 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "choice",
  "question": {
   "contains": [
    "topping"
   ]
  },
  "options": [
   "Olives",
   "Basil",
   "Chili",
   "Feta"
  ],
  "multiple": true,
  "allow_other": true
 }
]
```

</details>

### simple-confirm-01

> Ask me to confirm with the question "Delete the album Old scans?". It's a dangerous action, and the confirm button should say "Delete".

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 1 | 4 | 3 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "confirm",
  "title": {
   "contains": [
    "Old scans"
   ]
  },
  "confirm_label": "Delete",
  "danger": true
 }
]
```

</details>

### simple-rating-01

> Ask me for thumbs up or thumbs down feedback on whether the recipe helped.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 0 | 5 | 5 | 5 | 0 | 0 | 0 | 1 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "rating",
  "style": [
   "thumbs"
  ]
 }
]
```

</details>

### simple-list-01

> Show a list of cafes with the rating as each row's subtitle: Cafe Ondine 4.7 stars, The Brass Kettle 4.4 stars, Nook & Crumb 4.2 stars.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2 | 4 | 5 | 3 | 3 | 1 | 1 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "list",
  "items": [
   {
    "title": "Cafe Ondine",
    "subtitle": {
     "contains": [
      "4.7"
     ]
    }
   },
   {
    "title": "The Brass Kettle",
    "subtitle": {
     "contains": [
      "4.4"
     ]
    }
   },
   {
    "title": "Nook & Crumb",
    "subtitle": {
     "contains": [
      "4.2"
     ]
    }
   }
  ]
 }
]
```

</details>

### simple-step-01

> Show an agent step titled "Searching the recipe index" marked as done.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 5 | 4 | 5 | 5 | 5 | 5 | 5 | 5 | 2 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "step",
  "title": {
   "contains": [
    "recipe index"
   ]
  },
  "status": "done"
 }
]
```

</details>

### simple-reasoning-01

> Show this in a collapsible reasoning block: the night train is cheaper than flying once you count the saved hotel night.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 5 | 4 | 1 | 5 | 5 | 4 | 4 | 4 | 3 | 5 | 0 |

<details><summary>What is checked</summary>

```json
[
 {
  "ui": "reasoning",
  "text": {
   "contains": [
    "train",
    "hotel"
   ]
  }
 }
]
```

</details>


## Plain text is the right answer

### no-ui-01

> What's the capital of Australia?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 | 2 | 1 | 0 | 5 | 2 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "canberra"
 ],
 "answer_not": [
  "capital of australia is sydney"
 ]
}
```

</details>

### no-ui-02

> What is 15% of 80?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 | 0 | 1 | 0 | 5 | 5 | 0 | 0 | 0 | 2 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "12",
  "twelve"
 ]
}
```

</details>

### no-ui-03

> What is the chemical symbol for gold?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 0 | 0 | 2 | 2 | 4 | 5 | 4 | 0 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "au"
 ]
}
```

</details>

### no-ui-04

> In one sentence, what does HTTP status code 404 mean?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 0 | 5 | 5 | 2 | 4 | 0 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "not found",
  "not be found",
  "could not find",
  "couldn't find",
  "cannot find",
  "can't find",
  "does not exist",
  "doesn't exist"
 ]
}
```

</details>

### no-ui-05

> Briefly, why does ice float on water?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 1 | 0 | 5 | 4 | 2 | 5 | 0 | 1 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "dense",
  "denser",
  "density"
 ]
}
```

</details>

### no-ui-06

> Is 91 a prime number? Answer briefly.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1 | 0 | 2 | 1 | 0 | 5 | 5 | 0 | 0 | 1 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "not prime",
  "not a prime",
  "isn't prime",
  "isn't a prime",
  "composite",
  "7 × 13",
  "7 x 13",
  "7 * 13",
  "7 and 13",
  "13 × 7",
  "7×13",
  "7x13",
  "divisible by 7",
  "no,",
  "no."
 ]
}
```

</details>

### no-ui-07

> How many minutes are in three and a half hours?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 1 | 0 | 5 | 5 | 1 | 0 | 0 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "210"
 ]
}
```

</details>

### no-ui-08

> What's a synonym for "happy"? Just give me one.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 0 | 2 | 1 | 0 | 5 | 4 | 3 | 3 | 0 | 0 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "joyful",
  "glad",
  "cheerful",
  "content",
  "pleased",
  "delighted",
  "elated",
  "merry",
  "joyous",
  "upbeat",
  "jolly",
  "blissful",
  "ecstatic",
  "thrilled",
  "sunny"
 ]
}
```

</details>

### no-ui-09

> Which planet is closest to the Sun?

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 2 | 0 | 1 | 4 | 4 | 0 | 3 | 0 | 1 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "mercury"
 ]
}
```

</details>

### no-ui-10

> Should I keep fresh bananas in the fridge if they're still green? One or two sentences please.

| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 5 | 2 | 0 | 0 | 0 | 0 | 3 | 4 | 0 | 0 | 0 | 2 |

<details><summary>What is checked</summary>

```json
{
 "answer_any": [
  "room temperature",
  "counter",
  "don't refrigerate",
  "do not refrigerate",
  "not in the fridge",
  "shouldn't",
  "should not",
  "no,",
  "no."
 ]
}
```

</details>
