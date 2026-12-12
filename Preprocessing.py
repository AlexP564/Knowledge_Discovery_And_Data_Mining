import numpy as np
import pandas as pd

# Final DataFrame with all the information
df = pd.DataFrame()

def loadIdentities():
  
  global df
  
  identities_df_0 = pd.read_csv("./Datasets/identity_card_0.tsv", sep="\t")
  identities_df_1 = pd.read_csv("./Datasets/identity_card_1.csv")

  # Use the same column-names as in identity_1 (italian to english)
  identities_df_0.columns = identities_df_1.columns
  
  # Convert Roman numericals to Integer
  identities_df_0["international_id"] = identities_df_0["international_id"].apply(romanToInteger)
  
  # Remove Suffix "ius" from lastname and "us" from some firstname
  mask = ~identities_df_0["first_name"].isin(["Julius", "Marcus"]) # Julius & Marcus are the only valid names with us at the end
  identities_df_0.loc[mask, "first_name"] = (identities_df_0.loc[mask, "first_name"].fillna("").str.replace(r"us$", "", regex=True))
  identities_df_0["last_name"] = (identities_df_0["last_name"].fillna("").str.replace(r"ius$", "", regex=True))
  
  df = pd.concat([identities_df_0, identities_df_1], ignore_index=True)
  
  # Sanity Check if Columns are unique
  assert(df["international_id"].is_unique)
  assert(df["medical_id"].is_unique)
  assert(len(df) == 10000)
  
  return

def loadScoutingNotes():
  global df
  
  scouting_df = pd.read_csv("./Datasets/hockey_scouting_notes.csv")
  df = pd.merge(df, scouting_df, on="international_id", how="outer")
  
  # Sanity Check if Ids Match
  assert(len(df) == 10000)
  
  return

def loadPerformance():
  global df
  
  performance_df = pd.read_csv("./Datasets/performance.tsv", sep="\t")
  df = pd.merge(df, performance_df, on="international_id", how="outer")
  
  # Sanity Check if Ids Match
  assert(len(df) == 10000)
  
  return

def loadContracts():
  global df
  
  contracts_df = pd.read_pickle("./Datasets/contracts_competition.pkl")
  df = pd.merge(df, contracts_df, on="international_id", how="outer")
  
  # Sanity Check if Ids Match
  assert(len(df) == 10000)
  
  return

def loadMedicalInformation():
  global df
  
  medical_df = pd.read_excel("./Datasets/medical_information.xlsx", header=[1, 2])  # Ingnore row 0 => metadata
  
  # Brings the medical_id from row 2 into row 1
  medical_df.columns = pd.MultiIndex.from_tuples(
    [(medical_df.columns[0][1], medical_df.columns[0][1])] + list(medical_df.columns[1:])
  )
  medical_df.columns = medical_df.columns.get_level_values(0) # removes row 2 from header
  
  df = pd.merge(df, medical_df, on="medical_id", how="outer")
  
  # Sanity Check if Ids Match
  assert(len(df) == 10000)
  
  return

def loadMomNotes():
  global df
  
  notes_df = pd.read_json("./Datasets/moms_notes.json")
  notes_df = notes_df.dropna(subset=["first_name", "last_name"], how="all") # Remove Notes without Playername
  
  # Merge the notes dataframe to the dataset, use the name, lastname, age and birth city as identifiers
  df = pd.merge(df, notes_df, on=["first_name", "last_name", "age", "birth_city"], how="left")
  
  # Mom Notes have no identification, but two entries for Lillian Myers, Dataframe has two different Lillian Myers => humanly observed data and assignment of the Mom Note
  #
  # Lillian Myers (Austria): Professional 5 years, Elite Fittness Level => worst school grade 2.2
  # Lillian Myers (Switzerland): Professional 0 years, Average Fittness Level => better school grade 1.04
  #
  df = df.drop([1168, 9359])

  # Sanity Check if Ids Match
  assert(len(df) == 10000)
  
  return

def romanToInteger(roman_numbers):
  roman_numericals = {
    "I": 1, "V": 5, "X": 10, "L": 50,
    "C": 100, "D": 500, "M": 1000
  }
  
  previous_roman = 0
  final_integer = 0

  for char in reversed(roman_numbers):
    value = roman_numericals[char]
    if value < previous_roman:
      final_integer -= value
    else:
      final_integer += value
    previous_roman = value

  return final_integer

def checkDFValidity():
  global df
  
  valid = (
    df["age"].eq(df["age_in_years"]) |
    (df["age"].isna() & df["age_in_years"].isna())
  ).all()
  
  print(f"Age is correct in both columns: {valid}")
  
  return

def main():
  
  # Load the Datasets into the global dataframe df
  loadIdentities()
  loadScoutingNotes()
  loadPerformance()
  loadContracts()
  loadMedicalInformation()
  loadMomNotes()
  
  checkDFValidity()
  
  # Store the dataframe
  df.to_csv("./Datasets/mergedData.csv")
  
  return

if __name__ == "__main__":
  main()