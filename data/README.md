# Training data

`training.csv` has 26,550 different examples of 113 conditions. Each row is one condition and its symptoms.

| Source | Conditions | Rows | Licence |
| --- | --- | --- | --- |
| [Disease and symptoms dataset 2023](https://data.mendeley.com/datasets/2cxccsxydc/1), Bran Stark, Mendeley Data, doi:10.17632/2cxccsxydc.1 | 101 | 26,440 | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `Data/dataset.csv` in [healthcare-chatbot](https://github.com/itachi9604/healthcare-chatbot) | 12 | 110 | The repository does not name one |

The second source covers conditions that are common in India and too rare in the first one, such as dengue, malaria,
typhoid and tuberculosis. It has only 5 to 31 different examples for each of them.

Changes made to the data: 113 conditions were chosen, symptoms that mean the same were joined, a few links that make
no medical sense were removed, exact copies were removed, and at most 400 examples were kept for each condition.

Both datasets were made by computer from statistics about diseases and symptoms. They are not patient records.

To build the file again, download both files and run:

```
python -m ml.prepare_data "Disease and symptoms dataset.csv" dataset.csv
python -m ml.train
```
