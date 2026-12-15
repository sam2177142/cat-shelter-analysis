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

st.caption("Data Source: Sonoma County Animal Shelter Intake and Outcome")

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

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", f"{total_records:,}")
col2.metric("Original Variables", total_variables)
col3.metric("Cat Records", f"{total_cat_records:,}")
col4.metric("Cleaned Cat Records", f"{len(cats):,}")

# Display the number of records in each age group
st.subheader("Cat Records by Age Group")
st.dataframe(cats['Age Group'].value_counts(sort=False))

# Display the filtered dataset
st.subheader("Explore Shelter Records")

st.write(f"Displaying {len(filtered_outcomes):,} records.")

st.dataframe(
    filtered_outcomes,
    hide_index=True
)
