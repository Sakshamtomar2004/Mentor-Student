import requests

API_BASE = "http://localhost:8000"

mentors = [
    {
        "registration": {
            "name": "Dr. Anjali Sharma",
            "college": "IIT Delhi",
            "year": "Alumni",
            "degree": "PhD Computer Science"
        },
        "qa": {
            "skills": "Machine learning, deep learning, research methodology",
            "guidance": "Advice on academic research, publishing papers, career planning",
            "journey": "PhD from IITD, post-doc at Stanford, 5 years in industry R&D",
            "interests": "Artificial intelligence, neural networks, data ethics"
        }
    },
    {
        "registration": {
            "name": "Mr. Rohan Gupta",
            "college": "IIM Ahmedabad",
            "year": "Alumni",
            "degree": "MBA Finance"
        },
        "qa": {
            "skills": "Financial modeling, corporate finance, investment analysis",
            "guidance": "Tips for finance interviews, CFA preparation, networking strategies",
            "journey": "Consultant at McKinsey, VP at a venture fund, now independent advisor",
            "interests": "Fintech, startup funding, portfolio management"
        }
    },
    {
        "registration": {
            "name": "Ms. Priya Nair",
            "college": "BITS Pilani",
            "year": "Graduate Student",
            "degree": "MTech Data Science"
        },
        "qa": {
            "skills": "Data engineering, ETL pipelines, big data frameworks",
            "guidance": "Best practices for scalable data solutions, career paths in data engineering",
            "journey": "Built real-time data platforms at Flipkart and Amazon",
            "interests": "Apache Spark, Kafka, cloud data architectures"
        }
    },
    {
        "registration": {
            "name": "Dr. Vivek Patel",
            "college": "University of Michigan",
            "year": "Alumni",
            "degree": "PhD Statistics"
        },
        "qa": {
            "skills": "Bayesian statistics, experimental design, A/B testing",
            "guidance": "How to design experiments, interpret statistical results, publication process",
            "journey": "PhD in biostatistics, led analytics teams in healthcare startups",
            "interests": "Biostatistics, clinical trials, reproducible research"
        }
    },
    {
        "registration": {
            "name": "Mr. Arjun Singh",
            "college": "IIT Bombay",
            "year": "Graduate Student",
            "degree": "MTech Artificial Intelligence"
        },
        "qa": {
            "skills": "Computer vision, image processing, OpenCV",
            "guidance": "Building CV projects from scratch, research paper reviews",
            "journey": "Developed autonomous driving vision modules at a startup",
            "interests": "Deep learning, robotics, real-time vision systems"
        }
    },
    {
        "registration": {
            "name": "Ms. Kavita Rao",
            "college": "University of Oxford",
            "year": "Alumni",
            "degree": "MSc Applied Mathematics"
        },
        "qa": {
            "skills": "Numerical analysis, optimization, algorithm design",
            "guidance": "Strengthening math foundations, algorithmic thinking for DS",
            "journey": "Built optimization algorithms for finance and logistics",
            "interests": "Convex optimization, operations research"
        }
    },
    {
        "registration": {
            "name": "Dr. Neha Verma",
            "college": "IIM Bangalore",
            "year": "Alumni",
            "degree": "PhD Marketing Analytics"
        },
        "qa": {
            "skills": "Customer segmentation, predictive modeling, analytics dashboards",
            "guidance": "Implementing analytics in marketing, career transitions to analytics roles",
            "journey": "Led analytics teams at major FMCG brands",
            "interests": "Retail analytics, consumer behavior modeling"
        }
    },
    {
        "registration": {
            "name": "Mr. Siddharth Menon",
            "college": "Georgia Tech",
            "year": "Alumni",
            "degree": "MS Computer Science"
        },
        "qa": {
            "skills": "Natural language processing, transformers, BERT",
            "guidance": "NLP project roadmaps, fine-tuning large language models",
            "journey": "Implemented NLP pipelines for search at Google",
            "interests": "Language models, text mining, conversational AI"
        }
    },
    {
        "registration": {
            "name": "Dr. Anushka Iyer",
            "college": "Stanford University",
            "year": "Alumni",
            "degree": "PhD Computational Biology"
        },
        "qa": {
            "skills": "Bioinformatics, data integration, genome analysis",
            "guidance": "Combining biology and data science, research collaboration tips",
            "journey": "Published research in top journals, led bioinformatics at a biotech firm",
            "interests": "Genomics, single-cell analysis, systems biology"
        }
    },
    {
        "registration": {
            "name": "Ms. Radhika Desai",
            "college": "University of Cambridge",
            "year": "Graduate Student",
            "degree": "MPhil Machine Learning"
        },
        "qa": {
            "skills": "Reinforcement learning, decision making, RLlib",
            "guidance": "Getting started in reinforcement learning, project ideas, career paths",
            "journey": "Worked on RL agents for robotics at a research lab",
            "interests": "Deep RL, multi-agent systems, robotics"
        }
    }
]

# Loop through and send requests
for idx, mentor in enumerate(mentors, start=1):
    # Register mentor
    reg_resp = requests.post(
        f"{API_BASE}/mentor/register",
        json=mentor["registration"]
    )
    if not reg_resp.ok:
        print(f"[{idx}] Registration failed:", reg_resp.json())
        continue

    mentor_id = reg_resp.json()["mentor_id"]
    print(f"[{idx}] Registered mentor ID {mentor_id}")

    # Submit Q&A
    qa_payload = mentor["qa"]
    qa_payload["mentor_id"] = mentor_id

    qa_resp = requests.post(
        f"{API_BASE}/mentor/submit",
        json=qa_payload
    )
    if qa_resp.ok:
        print(f"[{idx}] Q&A submitted for mentor {mentor_id}")
    else:
        print(f"[{idx}] Q&A submission failed:", qa_resp.json())
