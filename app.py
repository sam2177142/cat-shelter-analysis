import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Configure the Streamlit application
st.set_page_config(
    page_title="Cat Shelter Adoption Analysis",
    page_icon="🐾",
    layout="wide"
)

# Display the project title and introduction
st.title("How Does a Cat's Age Relate to Its Length of Stay in an Animal Shelter?")

st.write(
    "This application explores how a cat's age relates to "
    "its length of stay in an animal shelter and adoption outcomes."
)

st.caption(
    "Data Source: [Sonoma County Animal Shelter Intake "
    "and Outcome](https://data.sonomacounty.ca.gov/"
    "Government/Animal-Shelter-Intake-and-Outcome/924a-vesw)"
)

st.caption(
    "Age Groups: Kittens (under 1 year), "
    "Adults (1 to under 7 years), "
    "Seniors (7 years and older)."
)

# Load the animal shelter dataset
shelter = pd.read_csv('animal_shelter.csv', low_memory=False)

# Store the original dataset size
total_records = len(shelter)
total_variables = len(shelter.columns)

# Remove duplicate records
shelter = shelter.drop_duplicates()

# Filter the dataset to only include cats
cats = shelter[shelter['Type'] == 'CAT'].copy()

total_cat_records = len(cats)

# Select the columns relevant to the analysis
cats = cats[[
    'Animal ID',
    'Impound Number',
    'Type',
    'Date Of Birth',
    'Intake Date',
    'Outcome Date',
    'Days in Shelter',
    'Intake Type',
    'Outcome Type'
]]

# Convert date columns to datetime format
cats['Date Of Birth'] = pd.to_datetime(
    cats['Date Of Birth'], errors='coerce'
)

cats['Intake Date'] = pd.to_datetime(
    cats['Intake Date'], errors='coerce'
)

cats['Outcome Date'] = pd.to_datetime(
    cats['Outcome Date'], errors='coerce'
)

# Convert days in shelter to a numeric value
cats['Days in Shelter'] = pd.to_numeric(
    cats['Days in Shelter'], errors='coerce'
)

# Remove records with missing birth or intake dates
cats = cats.dropna(subset=['Date Of Birth', 'Intake Date'])

# Calculate approximate age in years at intake
cats['Age at Intake'] = (
    cats['Intake Date'] - cats['Date Of Birth']
).dt.days / 365.25

# Remove records with invalid negative ages
cats = cats[cats['Age at Intake'] >= 0].copy()

# Extract the intake year
cats['Intake Year'] = cats['Intake Date'].dt.year

# Organize cats into age groups
cats['Age Group'] = pd.cut(
    cats['Age at Intake'],
    bins=[0, 1, 7, float('inf')],
    labels=['Kitten', 'Adult', 'Senior'],
    right=False
)

# Create interactive sidebar filters
st.sidebar.header("Filter Data")

st.sidebar.caption(
    "Age group and year filters update the analysis. "
    "The outcome filter applies to the records table."
)

# Filter by age group
age_groups = st.sidebar.multiselect(
    "Select Age Groups",
    options=['Kitten', 'Adult', 'Senior'],
    default=['Kitten', 'Adult', 'Senior']
)

# Filter by intake year
min_year = int(cats['Intake Year'].min())
max_year = int(cats['Intake Year'].max())

year_range = st.sidebar.slider(
    "Select Intake Year Range",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Filter by outcome type
outcome_types = sorted(
    cats['Outcome Type'].dropna().unique()
)

selected_outcomes = st.sidebar.multiselect(
    "Select Outcome Types",
    options=outcome_types,
    default=outcome_types
)

# Apply the age group and year filters
filtered_cats = cats[
    (cats['Age Group'].isin(age_groups)) &
    (cats['Intake Year'] >= year_range[0]) &
    (cats['Intake Year'] <= year_range[1])
].copy()

# Apply the outcome filter for record exploration
filtered_outcomes = filtered_cats[
    filtered_cats['Outcome Type'].isin(selected_outcomes)
].copy()

# Display dataset overview
st.header("Dataset Overview")

st.caption(
    "This overview represents the complete dataset "
    "before applying the interactive filters."
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Original Variables", total_variables)
col3.metric("Cat Records", f"{total_cat_records:,}")
col4.metric("Cleaned Cat Records", f"{len(cats):,}")

# Display the number of records in each age group
st.subheader("Cat Records by Age Group")
st.dataframe(cats['Age Group'].value_counts(sort=False))

# Select records with known outcomes
known_outcomes = filtered_cats.dropna(
    subset=['Outcome Type']
)

# Select records where cats were adopted
adopted_cats = known_outcomes[
    known_outcomes['Outcome Type'] == 'ADOPTION'
].copy()

# Keep valid shelter stays for length of stay analysis
adopted_stays = adopted_cats.dropna(
    subset=['Days in Shelter']
)

adopted_stays = adopted_stays[
    adopted_stays['Days in Shelter'] >= 0
]

# Display summary statistics
st.header("Adoption Analysis")

st.caption(
    "The analysis below responds to the age group and intake "
    "year filters. The outcome filter applies to the records table."
)

if len(known_outcomes) > 0:
    adoption_rate = (
        len(adopted_cats) / len(known_outcomes)
    ) * 100
else:
    adoption_rate = 0

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Adoption Records",
    f"{len(adopted_cats):,}"
)

col2.metric(
    "Adoption Rate",
    f"{adoption_rate:.1f}%" if len(known_outcomes) > 0 else "N/A"
)

col3.metric(
    "Average Stay",
    f"{adopted_stays['Days in Shelter'].mean():.1f} days"
    if not adopted_stays.empty else "N/A"
)

col4.metric(
    "Median Stay",
    f"{adopted_stays['Days in Shelter'].median():.1f} days"
    if not adopted_stays.empty else "N/A"
)

# Calculate shelter stay statistics by age group
st.header("Length of Stay by Age Group")

st.write(
    "This section compares how long kittens, adults, and "
    "senior cats stayed in the shelter before being adopted."
)

stay_summary = adopted_stays.groupby(
    'Age Group', observed=True
)['Days in Shelter'].agg(['count', 'mean', 'median'])

# Rename columns for readability
stay_summary = stay_summary.rename(columns={
    'count': 'Adoption Records with Valid Stays',
    'mean': 'Average Stay (Days)',
    'median': 'Median Stay (Days)'
})

st.dataframe(stay_summary.round(2))

# Compare average and median shelter stays
st.subheader("Average and Median Shelter Stay")

if not stay_summary.empty:
    fig, ax = plt.subplots(figsize=(9, 4))

    stay_summary[
        ['Average Stay (Days)', 'Median Stay (Days)']
    ].plot(
        kind='bar',
        ax=ax,
        color=['steelblue', 'mediumseagreen']
    )

    ax.set_title("Length of Stay Before Adoption")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Days in Shelter")
    ax.tick_params(axis='x', rotation=0)
    ax.legend()

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
else:
    st.info("No valid adoption records match the selected filters.")

# Visualize the distribution of shelter stays
st.subheader("Distribution of Shelter Stays")

if not adopted_stays.empty:
    fig, ax = plt.subplots(figsize=(9, 4))

    sns.boxplot(
        data=adopted_stays,
        x='Age Group',
        y='Days in Shelter',
        color='steelblue',
        ax=ax
    )

    ax.set_title("Distribution of Days Before Adoption")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Days in Shelter")

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "The boxplot shows the median, spread, and outliers "
        "in shelter stays for each age group."
    )
else:
    st.info("No valid adoption records match the selected filters.")

# Calculate adoption rates by age group
st.header("Adoption Rates by Age Group")

# Count records with known outcomes
outcome_counts = known_outcomes.groupby(
    'Age Group', observed=True
).size()

# Count adoption records
adoption_counts = adopted_cats.groupby(
    'Age Group', observed=True
).size()

# Create a summary DataFrame
adoption_summary = pd.DataFrame({
    'Known Outcomes': outcome_counts,
    'Adoptions': adoption_counts
})

adoption_summary = adoption_summary.fillna(0)

# Calculate adoption percentages
adoption_summary['Adoption Rate (%)'] = (
    adoption_summary['Adoptions'] /
    adoption_summary['Known Outcomes']
) * 100

st.dataframe(adoption_summary.round(2))

st.caption(
    "Adoption rates are calculated by dividing adoption "
    "records by records with known outcomes in each age group."
)

# Visualize adoption rates
if not adoption_summary.empty:
    fig, ax = plt.subplots(figsize=(9, 4))

    adoption_summary['Adoption Rate (%)'].plot(
        kind='bar',
        color='mediumseagreen',
        ax=ax
    )

    ax.set_title("Adoption Rate by Age Group")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Adoption Rate (%)")
    ax.set_ylim(0, 100)
    ax.tick_params(axis='x', rotation=0)

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
else:
    st.info("No known outcomes match the selected filters.")

# Compare shelter outcomes by age group
st.header("Shelter Outcomes by Age Group")

st.write(
    "This section compares adoption and other shelter "
    "outcomes across the three age groups."
)

if not known_outcomes.empty:

    # Calculate the number of each outcome by age group
    outcome_summary = pd.crosstab(
        known_outcomes['Age Group'],
        known_outcomes['Outcome Type']
    )

    st.subheader("Outcome Counts")
    st.dataframe(outcome_summary)

    # Convert outcome counts to percentages
    outcome_percentages = outcome_summary.div(
        outcome_summary.sum(axis=1), axis=0
    ) * 100

    st.subheader("Outcome Percentages")
    st.dataframe(outcome_percentages.round(2))

    # Create a stacked bar chart
    fig, ax = plt.subplots(figsize=(10, 5))

    outcome_percentages.plot(
        kind='bar',
        stacked=True,
        ax=ax,
        colormap='tab20'
    )

    ax.set_title("Shelter Outcome Distribution by Age Group")
    ax.set_xlabel("Age Group")
    ax.set_ylabel("Percentage of Known Outcomes")
    ax.set_ylim(0, 100)
    ax.tick_params(axis='x', rotation=0)

    ax.legend(
        title="Outcome Type",
        bbox_to_anchor=(1.05, 1),
        loc='upper left'
    )

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "Percentages are used to compare outcomes fairly "
        "because the age groups have different sample sizes."
    )

else:
    st.info("No known outcomes match the selected filters.")

# Display the filtered dataset
st.subheader("Explore Shelter Records")

st.write(f"Displaying {len(filtered_outcomes):,} records.")

st.dataframe(
    filtered_outcomes,
    hide_index=True
)

# Summarize the key findings
st.header("Key Findings")

st.caption(
    "These findings are based on the complete cleaned "
    "dataset with all age groups and intake years selected."
)

st.markdown("""
- **Length of stay:** Senior cats had the longest average
  shelter stay before adoption at 40.78 days, compared to
  34.72 days for adults and 32.43 days for kittens.

- **Median shelter stay:** Kittens and adults both had a
  median stay of 27 days, while seniors had a median
  stay of 30 days.

- **Adoption rates:** Adoption rates decreased with age.
  Kittens had the highest adoption rate at 60.50%,
  followed by adults at 45.20% and seniors at 19.52%.

- **Shelter outcomes:** Senior cats had the highest
  euthanasia rate at 41.17%, compared to 10.57% for
  adults and 5.51% for kittens.

- **Distribution of shelter stays:** All three age groups
  had outliers, indicating that some cats experienced
  unusually long stays before adoption.
""")

st.subheader("Conclusion")

st.write(
    "The results suggest that a cat's age is associated "
    "with its length of stay and adoption outcomes. "
    "Senior cats appear to face greater adoption challenges "
    "than younger cats. These findings may help animal "
    "shelters identify age groups that could benefit from "
    "targeted adoption campaigns, additional resources, "
    "and increased community awareness."
)

# Discuss the limitations of the analysis
st.header("Dataset Limitations")

st.markdown("""
- The dataset represents one animal shelter in Sonoma County
  and may not reflect trends at other shelters.
- Records with missing or invalid birth and intake dates
  were excluded from the analysis.
- The age of each cat is approximate and depends on the
  accuracy of the recorded date of birth.
- The number of records differs considerably between age groups.
- Length of stay comparisons only include adopted cats
  with valid shelter stay values.
- Adoption rates exclude records with missing outcomes.
- Other factors, such as health, breed, and behavior, may
  influence adoption outcomes.
- The results show an association between age and adoption
  outcomes but do not establish causation.
- Individual cats may appear in the dataset more than once
  if they entered the shelter multiple times.
""")
