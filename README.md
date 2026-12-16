# How Does a Cat's Age Relate to Its Length of Stay in an Animal Shelter?

## Project Overview

This project was developed as a final project for AIM111 - Introduction to Data Science. The purpose of this project is to explore how a cat's age relates to its length of stay in an animal shelter and its adoption outcomes.

The interactive Streamlit application compares kittens, adult cats, and senior cats using descriptive statistics and data visualizations.

## Live Application

https://cat-shelter-analysis.streamlit.app/

## Dataset

- Source: Sonoma County Animal Shelter Intake and Outcome
- Original records: 34,949
- Original variables: 24
- Cat records after duplicate removal: 12,157
- Cleaned cat records: 9,251

Dataset URL: https://data.sonomacounty.ca.gov/Government/Animal-Shelter-Intake-and-Outcome/924a-vesw

## Technologies Used

- Python
- Pandas
- Matplotlib
- Seaborn
- Streamlit
- GitHub

## Application Features

- Interactive filters for age group, intake year, and outcome type
- Dataset overview and summary statistics
- Average and median shelter stay comparisons
- Boxplots showing the distribution of shelter stays
- Adoption rate comparisons by age group
- Stacked bar chart comparing shelter outcomes
- Interactive shelter records table
- Key findings, conclusion, and dataset limitations

## Age Groups

- Kitten: Under 1 year old
- Adult: 1 to under 7 years old
- Senior: 7 years and older

## Key Findings

| Age Group | Average Stay Before Adoption | Median Stay | Adoption Rate |
|---|---:|---:|---:|
| Kitten | 32.43 days | 27 days | 60.50% |
| Adult | 34.72 days | 27 days | 45.20% |
| Senior | 40.78 days | 30 days | 19.52% |

Senior cats had the longest average shelter stay before adoption and the lowest adoption rate. Senior cats also had the highest percentage of euthanasia outcomes at 41.17%.

## Conclusion

The results suggest that a cat's age is associated with its length of stay and adoption outcomes. Senior cats appear to face greater adoption challenges than younger cats.

These findings may help animal shelters identify age groups that could benefit from targeted adoption campaigns, additional resources, and increased community awareness.

## Limitations

The dataset represents one animal shelter and may not reflect trends at other shelters. Records with missing or invalid dates were excluded, and the number of records differs between age groups. Other factors, such as health, breed, and behavior, may also influence adoption outcomes.

The results demonstrate an association between age and adoption outcomes but do not establish causation.
