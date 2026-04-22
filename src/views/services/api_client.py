import requests

BASE_URL = "http://localhost:5000/api/v1/data"

def generate_summary(meeting_id):
    return requests.post(
        f"{BASE_URL}/meetings/{meeting_id}/summary"
    ).json()

def generate_action_items(meeting_id):
    return requests.post(
        f"{BASE_URL}/meetings/{meeting_id}/action-items"
    ).json()

def generate_report(meeting_id):
    return requests.post(
        f"{BASE_URL}/meetings/{meeting_id}/report"
    ).json()

def ask_question(meeting_id, question):
    response = requests.post(
        f"{BASE_URL}/index/answer/{meeting_id}",
        json={
            "text": question,
            "limit": 5
        }
    )

    if response.status_code == 200:
        return response.json() 
    
    return {
        "error" : True,
        "status_code" : response.status_code,
        "message": response.text
    }

