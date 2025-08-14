import os
import pandas as pd
from dotenv import load_dotenv
import requests

load_dotenv()
github_token = os.getenv('GITHUB_TOKEN')
repo_owner = "Subashkhanal2580"
repo_name = "Daily_Analytics_System"
branch = "main"

def fetch_github_csv_files(repo_owner, repo_name, branch='main'):
    """
    Fetch CSV files from a GitHub repository and return them as a DataFrame.
    """

    token=os.getenv('GITHUB_TOKEN')
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }
      # Step 1: Get branch SHA
    sha_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/refs/heads/{branch}"
    sha_resp = requests.get(sha_url, headers=headers)
    sha_resp.raise_for_status()
    sha = sha_resp.json()["object"]["sha"]

     # Step 2: Get full file tree recursively
    tree_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/git/trees/{sha}?recursive=1"
    tree_resp = requests.get(tree_url, headers=headers)
    tree_resp.raise_for_status()
    tree = tree_resp.json()["tree"]

     # Step 3: Filter for CSV files
    csv_paths = [item["path"] for item in tree if item["type"] == "blob" and item["path"].lower().endswith(".csv")]
    
    if not csv_paths:
        raise FileNotFoundError("No CSV files found in the repository.")
    
     # Step 4: Download and concatenate
    dfs = []
    for path in csv_paths:
        raw_url = f"https://raw.githubusercontent.com/{repo_owner}/{repo_name}/{branch}/{path}"
        print(f"Loading: {raw_url}")
        try:
            df = pd.read_csv(raw_url, low_memory=False)
            df["__source_file"] = path  # keep track of origin
            dfs.append(df)
        except Exception as e:
            print(f"Failed to read {path}: {e}")

    # step 5: Concatenate all DataFrames
    if dfs:
        combined_df = pd.concat(dfs, ignore_index=True)
        print(f"The first few rows of the combined DataFrame:\n{combined_df.head()}")
        return combined_df
    else:
        raise ValueError("No valid CSV files could be read from the repository.")


fetch_github_csv_files(repo_owner, repo_name, branch)