#############################################
# Lab 10: Survival Analysis Lab #
#-------------------------------------------#
# Odelia Asher # oasher@usf.edu # 11/01/2026
#############################################

""" This scripts performs a Kaplan-Meier log-rank test on one
 dataset and a Cox proportional hazards test on another dataset"""


# Imports
import matplotlib.pyplot as plt
import pandas as pd
from lifelines import KaplanMeierFitter
from lifelines.statistics import logrank_test
from lifelines import CoxPHFitter


# Specify data file
logrank_file_path = "km_logrank_readmission.csv"

# Specify column names
time_column = "time_days"
event_column = "readmitted"
null_grouping_variable = "sex"
group_column = "treatment_group"

# Load data
df = pd.read_csv(logrank_file_path)

""" Perform the log-rank test with time to hosputal readmission after discharge 
 for heat failure, followed for 180 days, as the outcome (dependent) variable
 """
# Initialize the fitter
kmf = KaplanMeierFitter()
fig,ax = plt.subplots(figsize=(10,6))

# Initialize the log_rank test
logrank_result = None

# Plot curve(s)
if group_column and group_column in df.columns:
    # Plot multiple curves grouped by a categorical variable
    for group_name, group_df in df.groupby(group_column):
        kmf.fit (
            durations = group_df[time_column],
            event_observed = group_df[event_column],
            label = f"Group {group_name}",
        )
        # show_censors = True adds tick marks where data point were censored
        kmf.plot_survival_function(ax=ax, show_censors = True)

    flag = df[group_column].astype(str).str.strip().str.lower()
    standard_care = df[flag == "standard care"]
    telehealth = df[flag == "telehealth follow-up"]

    if len (standard_care) > 0 and len (telehealth) > 0:
        logrank_result = logrank_test(
            durations_A = standard_care[time_column],
            durations_B = telehealth [time_column],
            event_observed_A = standard_care[event_column],
            event_observed_B = telehealth [event_column],
        )
        print ("Log-rank test: Standard care vs. Telehealth follow-up")
        print (f"n (Standard care) = {len(standard_care)}")
        print (f" n (Telehealth follow-up) = {len(telehealth)}")
        print (f"test statistic (chi square) = {logrank_result.test_statistic:.4f}")
        print (f" p-value = {logrank_result.p_value:.4g}")
    else:
        print ("Log-rank test has skipped: both groups must be present in the data")
else:
    # Plot a single curve for the entire dataset
    kmf.fit(
        durations = df[time_column],
        event_observed = df[event_column],
        label = "Full Cohort",
    )

plt.title ("Kaplan-Meier Survival Curve", fontsize = 42)
plt.xlabel ("Time (Days)", fontsize = 12)
plt.ylabel ("Probability of Remaining Readmission-Free", fontsize = 12)
plt.xlim (0,180)
plt.ylim (0,1.05) # Constrain y-axis from 0% to 100%
plt.grid (True, linestyle = "--", alpha = 0.6)
plt.legend (loc = "lower left")
plt.tight_layout()

# Save Log-rank plot
plt.savefig ("../readmission_km.png")

# Display Log-rank plot
plt.show()

""" Perform the proportional hazards test with time to all-cause death after heart
failure diagnosis, followed for up to 36 months, as the outcome (dependent) variable
"""

# Specify the proportional hazards dataset
cox_file_path = "cox_ph_heart_failure_survival.csv"

# Specify column names
time_column = "time_months"
event_column = "death"
continuous_covariates = ["age", "bmi", "systolic_bp", "ejection_fraction"]
binary_covariates = ["sex", "diabetes", "smoker", "chronic_kidney_disease","beta_blocker"]
ordinal_covariates = ["nyha_class"]

# Load the proportional hazards dataset from file
df = pd.read_csv(cox_file_path)

# Convert "sex" column to binary (0/1)
df["sex"] = df["sex"].astype(str).str.strip().str.lower().map({"male":1, "female":0})

# Data cleaning
model_df = df[[time_column, event_column]+ continuous_covariates + binary_covariates + ordinal_covariates]
model_df=model_df.dropna()

# Fit Cox Proportional Hazards Model
cph = CoxPHFitter()
cph.fit(model_df, duration_col= time_column, event_col= event_column)

# Results
cph.print_summary(decimals = 3)

# Check proportional hazards assumption
cph.check_assumptions (model_df, p_value_threshold = 0.05, show_plots=False)

# Plot 1: Hazard Ratios (Forest plot)
fig,ax = plt.subplots(figsize=(8,5))
cph.plot(hazard_ratios=True, ax = ax)
ax.axvline (1, color="gray", linestyle = "--")
ax.set_title ("Cox PH Model: Hazard Ratios (95% CI)", fontsize=14)
ax.set_xlabel ("Hazard Ratio", fontsize=12)
plt.tight_layout()
plt.savefig ("../proportional_hazards.png", dpi = 300)

# Display plots
plt.show()