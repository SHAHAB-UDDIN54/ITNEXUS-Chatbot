import sys
import os
sys.path.append(os.getcwd())
from ingestion.embedding import create_embedding
from database.vector_store import store_embedding

team_members = [
    {
        "name": "Namos Khan",
        "designation": "CEO",
        "bio": "Namos Khan is the CEO of ITNexus, leading innovation through AI, custom software, and digital solutions that empower businesses to grow worldwide."
    },
    {
        "name": "Fazal E Sarim",
        "designation": "CTO",
        "bio": "Fazal E Sarim is the CTO of ITNexus. Technology leader focused on AI, scalable software architecture, and innovative digital transformation."
    },
    {
        "name": "Gull Chaman",
        "designation": "Business Development Manager",
        "bio": "Gull Chaman is the Business Development Manager at ITNexus, helping businesses grow through AI, custom software, and digital solutions."
    },
    {
        "name": "Syed Muhammad Shayal",
        "designation": "Telecom Engineer Networking Specialist",
        "bio": "Syed Muhammad Shayal is a Telecom and Networking Specialist at ITNexus, delivering secure, scalable communication infrastructure and enterprise connectivity solutions."
    },
    {
        "name": "Muhammad Hasnain",
        "designation": "Mobile App Developer (Android/iOS)",
        "bio": "Muhammad Hasnain is a Mobile App Developer at ITNexus, building high-performance Android and iOS applications with seamless user experiences and scalable solutions."
    },
    {
        "name": "Shahab ud Din",
        "designation": "AI Engineer",
        "bio": "Shahab ud Din is an AI Engineer at ITNexus, developing intelligent, data-driven solutions that automate workflows and enhance business performance."
    },
    {
        "name": "Aqsa Ali",
        "designation": "Digital Marketing Specialist",
        "bio": "Aqsa Ali is a Digital Marketing Specialist at ITNexus, driving brand growth through SEO, social media, paid campaigns, and data-driven strategies."
    },
    {
        "name": "Shumail Khan",
        "designation": "WordPress Developer",
        "bio": "Shumail Khan is a WordPress Developer at ITNexus, creating fast, secure, and responsive websites tailored to business goals and user experience."
    },
    {
        "name": "Syed Hamza",
        "designation": "Full Stack Developer",
        "bio": "Syed Hamza is a Full Stack Developer at ITNexus, building scalable web applications with modern technologies, robust backends, and intuitive user interfaces."
    },
    {
        "name": "Ryan Ali",
        "designation": "Cloud Engineer",
        "bio": "Ryan Ali is a Cloud Engineer at ITNexus, designing secure, scalable cloud infrastructure to optimize performance, reliability, and business growth."
    },
    {
        "name": "Essa Raza",
        "designation": "MERN Stack Developer",
        "bio": "Essa Raza is a MERN Stack Developer at ITNexus, building scalable, high-performance web applications with modern, secure, and efficient solutions."
    },
]

print("Inserting team members into database...")

for member in team_members:
    content = (
        f"Team Member: {member['name']}\n"
        f"Designation: {member['designation']}\n"
        f"Company: ITNexus (itnexus.org)\n"
        f"Bio: {member['bio']}\n"
        f"Q: Who is {member['name']}?\n"
        f"A: {member['name']} is the {member['designation']} at ITNexus. {member['bio']}\n"
        f"Q: What is the designation of {member['name']}?\n"
        f"A: {member['name']} is the {member['designation']} at ITNexus.\n"
        f"Q: What does {member['name']} do?\n"
        f"A: {member['bio']}"
    )
    embedding = create_embedding(content)
    store_embedding(
        content=content,
        embedding=embedding,
        metadata={
            "source_url": "https://itnexus.org/team",
            "title": f"Team Member - {member['name']}",
            "type": "team_member"
        }
    )
    print(f"Inserted: {member['name']} - {member['designation']}")

print("\nAll team members inserted successfully!")
