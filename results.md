python convert_csv_to_avro.py --csv bitcoin_price_Training.csv --out bitcoin_price.avro --samples 5

1) Inferring schema from: bitcoin_price_Training.csv

--- Inferred AVRO schema ---
{
  "type": "record",
  "name": "BitcoinPriceRecord",
  "namespace": "com.example.bitcoin",
  "fields": [
    {
      "name": "Date",
      "type": [
        "null",
        "string"
      ],
      "default": null,
      "doc": "Source column: Date"
    },
    {
      "name": "Open",
      "type": [
        "null",
        "double"
      ],
      "default": null,
      "doc": "Source column: Open"
    },
    {
      "name": "High",
      "type": [
        "null",
        "double"
      ],
      "default": null,
      "doc": "Source column: High"
    },
    {
      "name": "Low",
      "type": [
        "null",
        "double"
      ],
      "default": null,
      "doc": "Source column: Low"
    },
    {
      "name": "Close",
      "type": [
        "null",
        "double"
      ],
      "default": null,
      "doc": "Source column: Close"
    },
    {
      "name": "Volume",
      "type": [
        "null",
        "string"
      ],
      "default": null,
      "doc": "Source column: Volume"
    },
    {
      "name": "Market_Cap",
      "type": [
        "null",
        "string"
      ],
      "default": null,
      "doc": "Source column: Market Cap"
    }
  ]
}

2) Converting CSV -> AVRO: bitcoin_price.avro
✅ Written 7 records into bitcoin_price.avro

3) Reading back AVRO and printing 5 sample records

--- AVRO Writer Schema (from file header) ---
{
  "type": "record",
  "name": "com.example.bitcoin.BitcoinPriceRecord",
  "fields": [
    {
      "default": null,
      "doc": "Source column: Date",
      "name": "Date",
      "type": [
        "null",
        "string"
      ]
    },
    {
      "default": null,
      "doc": "Source column: Open",
      "name": "Open",
      "type": [
        "null",
        "double"
      ]
    },
    {
      "default": null,
      "doc": "Source column: High",
      "name": "High",
      "type": [
        "null",
        "double"
      ]
    },
    {
      "default": null,
      "doc": "Source column: Low",
      "name": "Low",
      "type": [
        "null",
        "double"
      ]
    },
    {
      "default": null,
      "doc": "Source column: Close",
      "name": "Close",
      "type": [
        "null",
        "double"
      ]
    },
    {
      "default": null,
      "doc": "Source column: Volume",
      "name": "Volume",
      "type": [
        "null",
        "string"
      ]
    },
    {
      "default": null,
      "doc": "Source column: Market Cap",
      "name": "Market_Cap",
      "type": [
        "null",
        "string"
      ]
    }
  ]
}

--- Sample records ---
1. {'Date': 'Aug 07, 2017', 'Open': 3212.78, 'High': 3397.68, 'Low': 3180.89, 'Close': 3378.94, 'Volume': '1,482,280,000', 'Market_Cap': '52,987,300,000'}
2. {'Date': 'Aug 06, 2017', 'Open': 3257.61, 'High': 3293.29, 'Low': 3155.6, 'Close': 3213.94, 'Volume': '1,105,030,000', 'Market_Cap': '53,720,900,000'}
3. {'Date': 'Aug 05, 2017', 'Open': 2897.63, 'High': 3290.01, 'Low': 2874.83, 'Close': 3252.91, 'Volume': '1,945,700,000', 'Market_Cap': '47,778,200,000'}
4. {'Date': 'Aug 04, 2017', 'Open': 2806.93, 'High': 2899.33, 'Low': 2743.72, 'Close': 2895.89, 'Volume': '1,002,120,000', 'Market_Cap': '46,276,200,000'}
5. {'Date': 'Aug 03, 2017', 'Open': 2709.56, 'High': 2813.31, 'Low': 2685.14, 'Close': 2804.73, 'Volume': '804,797,000', 'Market_Cap': '44,666,400,000'}
