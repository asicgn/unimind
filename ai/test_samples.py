import json
from ai_service import analyze_text

SAMPLES = {
    "Sample_1_Project_Planning_Notes": """
Project Planning Notes
We discussed the next steps for the UniMind project today. Isa wants to complete the main features before the next demo.
Efe will continue working on the application features. Asiye will improve the design, and Esra will test the AI analysis results.
Süleyman suggested making the application easier to use. Zafer will follow the team's progress and check Jira tasks.
We agreed to focus on fixing existing issues first. The team also decided to test different text samples before the next demo.
The exact demo date is not confirmed yet. Everyone should update their tasks in Jira by the end of the week.
""",
    "Sample_2_Team_Meeting_Notes": """
Team Meeting Notes
We had a short meeting about the UniMind project today.
Isa said we need to finish the main features soon. Süleyman mentioned that the app should be easy to use. Zafer asked everyone to share their progress.
Efe is working on the main features. Asiye is making some changes to the design. Esra is testing the application.
We also talked about some problems with AI analysis results. Some summaries are not clear enough. We need to test more sample texts and fix any issues we find.
No final date was decided for the next meeting. Everyone will continue working on their tasks and update Jira.
""",
    "Sample_3_Lecture_and_Research_Notes": """
Lecture and Research Notes
Today we talked about artificial intelligence in class. AI can make daily tasks easier and help people analyze information faster.

The teacher mentioned that machine learning is an important part of AI. I also read an article about how AI is used in education. For example, it can help students learn at their own pace.

But there are some concerns about data privacy and incorrect results. We need to research these topics more.

I should find two academic articles for the assignment. The deadline is next Wednesday. Also, I need to review the difference between AI and machine learning before the exam.
""",
}

if __name__ == "__main__":
    for name, text in SAMPLES.items():
        print(f"\n=== {name} ===")
        print(json.dumps(analyze_text(text), indent=2, ensure_ascii=False))
