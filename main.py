import os
import json
try:
    from urllib.parse import urlparse
    print("urllib.parse imported successfully")
except ImportError:
    print("Error: urllib.parse not found. Please ensure Python 3.8+ is installed.")
    exit(1)
from github import Github
from pydantic import BaseModel

# Pydantic model for structured repo data
class RepoDetails(BaseModel):
    full_name: str
    file_structure: list[dict]  # List of {name, type}
    about: str | None
    repo_url: str
    branches: list[str]
    tags: list[str]
    topics: list[str]
    stars: int
    forks: int
    license: str | None
    created_at: str  # UTC datetime
    languages: list[str]
    issues: list[dict]  # List of {number, title, state}
    releases: list[dict]  # List of {name, tag_name, published_at}
    pull_requests: list[dict]  # List of {number, title, state}
    commits: list[dict]  # List of {sha, commit_message, author, date}
    contributors: list[dict]  # List of {login, contributions}

# Hardcoded GitHub token
GITHUB_TOKEN = "ADD YOUR TOKEN HERE"
print("GitHub client initializing...")

# Initialize GitHub client
try:
    g = Github(GITHUB_TOKEN)
    print("GitHub client initialized")
except Exception as e:
    print(f"Failed to initialize GitHub client: {e}")
    exit(1)

# Function to extract owner and repo name from URL
def parse_github_url(url: str) -> tuple[str, str]:
    print(f"Parsing URL: {url}")
    parsed = urlparse(url)
    path = parsed.path.strip("/").split("/")
    if len(path) < 2:
        raise ValueError("Invalid GitHub URL. Expected format: https://github.com/owner/repo")
    return path[0], path[1]

# Function to fetch repo details
def fetch_repo_details(url: str) -> dict:
    try:
        print(f"Fetching details for {url}")
        owner, repo_name = parse_github_url(url)
        repo = g.get_repo(f"{owner}/{repo_name}")
        print(f"Successfully fetched repo: {repo.full_name}")

        # Fetch file structure (top-level files and directories)
        contents = repo.get_contents("")
        file_structure = [{"name": content.name, "type": content.type} for content in contents]
        print(f"File structure: {file_structure}")

        # Fetch branches
        branches = [branch.name for branch in repo.get_branches()]
        print(f"Branches: {branches}")

        # Fetch tags
        tags = [tag.name for tag in repo.get_tags()]
        print(f"Tags: {tags}")

        # Fetch topics
        topics = repo.get_topics()
        print(f"Topics: {topics}")

        # Fetch languages
        languages_dict = repo.get_languages()
        print(f"Languages dict: {languages_dict}")
        languages = list(languages_dict.keys()) if languages_dict else []
        print(f"Languages list: {languages}")

        # Fetch issues (all states, no per_page)
        issues = [{"number": issue.number, "title": issue.title, "state": issue.state} for issue in repo.get_issues(state="all")]
        print(f"Issues: {issues[:5]}...")  # Show first 5 for brevity

        # Fetch releases
        releases = [{"name": release.name, "tag_name": release.tag_name, "published_at": release.published_at.isoformat() + "Z" if release.published_at else None} for release in repo.get_releases()]
        print(f"Releases: {releases[:5]}...")  # Show first 5 for brevity

        # Fetch pull requests (all states, no per_page)
        pull_requests = [{"number": pr.number, "title": pr.title, "state": pr.state} for pr in repo.get_pulls(state="all")]
        print(f"Pull requests: {pull_requests[:5]}...")  # Show first 5 for brevity

        # Fetch commits (limited to 100 as a git log proxy)
        commits = [{"sha": commit.sha, "commit_message": commit.commit.message, "author": commit.commit.author.name, "date": commit.commit.author.date.isoformat() + "Z"} for commit in repo.get_commits()]
        print(f"Commits: {commits[:5]}...")  # Show first 5 for brevity

        # Fetch contributors
        contributors = [{"login": contributor.login, "contributions": contributor.contributions} for contributor in repo.get_contributors()]
        print(f"Contributors: {contributors[:5]}...")  # Show first 5 for brevity

        repo_data = {
            "full_name": repo.full_name,
            "file_structure": file_structure,
            "about": repo.description,
            "repo_url": repo.html_url,
            "branches": branches,
            "tags": tags,
            "topics": topics,
            "stars": repo.stargazers_count,
            "forks": repo.forks_count,
            "license": repo.license.name if repo.license else None,
            "created_at": repo.created_at.isoformat() + "Z",
            "languages": languages,
            "issues": issues,
            "releases": releases,
            "pull_requests": pull_requests,
            "commits": commits,
            "contributors": contributors
        }
        print(f"Data before validation: {repo_data}")
        return RepoDetails(**repo_data).dict()
    except Exception as e:
        print(f"Error in fetch_repo_details: {e}")
        return {"error": f"Failed to fetch repo details: {e}"}

# Function to save data as JSON file with repo name
def save_to_json(data: dict, url: str):
    try:
        owner, repo_name = parse_github_url(url)
        output_file = f"{repo_name}.json"
        print(f"Saving to {output_file}")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print(f"Repo details saved to {output_file}")
    except Exception as e:
        print(f"Error saving JSON: {e}")

# Main execution
if __name__ == "__main__":
    repo_url = input("Enter GitHub repository URL (e.g., https://github.com/PyGithub/PyGithub): ")
    repo_details = fetch_repo_details(repo_url)
    print("Repository Details:")
    print(json.dumps(repo_details, indent=2))
    save_to_json(repo_details, repo_url)