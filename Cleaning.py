import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

# heights in cm: remove "cm" and convert to float, heights in m: remove "m" and convert to cm (and float)
def normalizeHeightUnits(x,round_to=2):
    if pd.isna(x):
        return np.nan
    x = str(x)
    if "cm" in x:
        return np.round(float(x.replace("cm", "")),int(round_to))
    elif "m" in x:
        return np.round(float(x.replace("m", "")) * 100,int(round_to))
    return np.nan

# remove "kg", convert to float, and round up to two decimal places
def normalizeWeightUnits(x, round_to=2):
    if pd.isna(x):
        return np.nan
    x = str(x)
    return np.round(float(x.replace("kg", "")),int(round_to))

# remove "%" from body_fat_percentage
def normalizeBodyFatUnits(x):
    if pd.isna(x):
        return np.nan
    x = str(x).replace("%", "")
    return float(x)

# print NaNs plus comparison columns as well as the total number of NaNs
def checkForNaN(df, column, comparison_columns, verbose=True):
    col = df[column]
    count_nan = 0
    rows_nan = []

    for i in range(len(df)):
        val = col.iloc[i]
        if pd.isna(val):
            count_nan += 1
            rows_nan.append(i)
            if verbose:
                print(f"NAN in {column}, comparison columns are: ")
                print(df[comparison_columns].iloc[i])
                print("\n")
    print(f"NANs COUNT in {column}: {count_nan}\n")

    return rows_nan


# print NaNs, upper and lower outliers (specified by upper_limit and lower_limit, respectively) 
# plus comparison columns as well as the total number of NaNs & outliers
def checkForNaNAndOutliers(df, column, lower_limit, upper_limit, comparison_columns, verbose=True):
    col = pd.to_numeric(df[column], errors="coerce")

    count_lower, count_upper, count_nan = 0, 0, 0
    rows_lower, rows_upper, rows_nan = [], [], []
    for i in range(len(df)):
        val = col.iloc[i]
        if pd.isna(val):
            count_nan += 1
            rows_nan.append(i)
            if verbose:
                print("NAN, comparsion columns are: ")
                print(df[comparison_columns].iloc[i])
                print("\n")

        if pd.notna(val) and float(val) < lower_limit:
            count_lower += 1
            rows_lower.append(i)
            if verbose:
                print(f"BELOW ({val}), comparsion columns are: ")
                print(df[comparison_columns].iloc[i])
                print("\n")

        if pd.notna(val) and float(val) > upper_limit:
            count_upper += 1
            rows_upper.append(i)
            if verbose:
                print(f"ABOVE ({val}), comparsion columns are: ")
                print(df[comparison_columns].iloc[i])
                print("\n")
    
    print("BELOW LOWER LIMIT COUNT: ", count_lower)
    print("ABOVE UPPER LIMIT COUNT: ", count_upper)
    print(f"NANs COUNT: {count_nan}\n")

    return rows_upper, rows_lower, rows_nan

# plot boxplots
def plotBoxplots(df, columns=None, save_fig=False, save_name=f'boxplots.png'):
    if columns is None:
        columns = df.select_dtypes(include="number").columns
    
    plt.figure()
    df[columns].boxplot(rot=45)
    plt.title("Boxplots")
    if save_fig:
        plt.savefig(os.path.join('Figures',save_name), dpi = 300)
    plt.show()

# plot scatterplots colored by a specified category
def plotScatterPlots(df, columns, categories, save_fig=False, save_name="scatter_plots"):
    for i in range(len(columns)):
        for j in range(i+1, len(columns)):
            plt.figure()
            categ = df[categories].unique()
            for c in categ:
                df_categ = df[df[categories] == c]
                plt.scatter(df_categ[columns[i]], df_categ[columns[j]], label=c, marker='*')
            plt.title(f"{columns[i]} versus {columns[j]}")
            plt.xlabel(columns[i])
            plt.ylabel(columns[j])
            plt.legend()
            if save_fig:
                plt.savefig(os.path.join('Figures',f"{save_name}_{columns[i]}_{columns[j]}.png"), dpi = 300)
            plt.show()