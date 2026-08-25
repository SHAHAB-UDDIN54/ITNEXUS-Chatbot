import sys
import os
sys.path.append(os.getcwd())
from ingestion.embedding import create_embedding
from database.vector_store import store_embedding

projects = [
    {
        "name": "ALI Travelers",
        "subtitle": "Smart Travel & Tour Booking Platform",
        "description": "ALI Travelers is a modern travel and tour booking platform designed to simplify travel planning and online reservations for travelers exploring Pakistan. Features include destination discovery, tour package management, online reservations, travel itinerary planning, and secure online payments.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "Online tour booking, Destination discovery, Tour package management, Travel itinerary planning, Hotel & accommodation listings, Secure online payments, Booking management, Customer accounts & profiles, Reviews & ratings, Google Maps integration, Admin management dashboard, Email notifications, Analytics & reporting, Responsive modern UI"
    },
    {
        "name": "MediFlow AI",
        "subtitle": "AI Healthcare Management Platform",
        "description": "MediFlow AI is a comprehensive healthcare management platform built to help clinics, hospitals, and healthcare providers digitize patient care and streamline daily operations through AI-powered automation. Centralizes appointment scheduling, patient management, EMR, telemedicine, billing, and clinical workflows.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered healthcare management, Online appointment booking, Electronic Medical Records (EMR), Patient management system, Doctor scheduling, Telemedicine & video consultations, Digital prescriptions, Billing & invoicing, Patient portal, Healthcare analytics & reporting, AI-powered health insights, Notifications & reminders, Role-based access control"
    },
    {
        "name": "BuildFlow AI",
        "subtitle": "AI Construction Management Platform",
        "description": "BuildFlow AI is an enterprise-grade construction management platform built to help contractors, developers, and construction companies manage large-scale projects with AI-powered automation and real-time operational insights. Centralizes project planning, budgeting, workforce coordination, procurement, inspections, and progress monitoring.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered project planning, Construction project management, Budget estimation & cost tracking, Workforce & contractor management, Procurement & material management, Site inspections & quality control, Real-time progress monitoring, Equipment & asset management, Risk prediction & AI insights, Project analytics & executive dashboards, Document management, Role-based access control"
    },
    {
        "name": "FleetOps AI",
        "subtitle": "Intelligent Fleet Management Platform",
        "description": "FleetOps AI is an enterprise-grade fleet management platform designed to help logistics companies, transportation providers, and delivery businesses manage their entire fleet through AI-powered automation and real-time intelligence.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered fleet management, Real-time GPS vehicle tracking, Smart route optimization, Driver management & performance tracking, Predictive vehicle maintenance, Dispatch & shipment management, Fuel consumption monitoring, Geofencing & instant alerts, Fleet analytics & KPI dashboards, Delivery performance reporting, Role-based access control"
    },
    {
        "name": "ProcureFlow AI",
        "subtitle": "Intelligent Procurement Management Platform",
        "description": "ProcureFlow AI is an enterprise procurement management platform designed to streamline purchasing operations, vendor collaboration, inventory management, and approval workflows through AI-powered automation.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered procurement automation, Purchase requisition management, RFQ & purchase order management, Vendor & supplier management, Invoice validation & processing, Multi-level approval workflows, Inventory management, Contract management, Supplier scorecards & performance tracking, Spend analytics & AI insights, Audit logs & workflow monitoring"
    },
    {
        "name": "LexiFlow AI",
        "subtitle": "AI Legal Document Automation Platform",
        "description": "LexiFlow AI is an AI-powered legal document automation platform built to simplify the creation of professional, compliant, and legally structured documents for businesses, startups, and legal professionals.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered legal document generation, Contract & agreement builder, NDA & employment agreement creation, Privacy Policy & Terms of Service generator, Compliance validation & AI review, Custom legal document templates, PDF export & document management, Digital signature readiness, Secure cloud storage, Version history & collaboration"
    },
    {
        "name": "HabibiOS AI",
        "subtitle": "Smart Restaurant Management Platform",
        "description": "HabibiOS AI is a comprehensive restaurant operating system built to modernize restaurant management through AI-powered automation and real-time operational insights. Manages digital menus, online table reservations, order processing, kitchen workflows, inventory tracking, staff scheduling, and sales reporting.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered restaurant management, Digital menu management, Online table reservations, Order & kitchen management, Multi-branch administration, Inventory & stock tracking, Staff scheduling & management, Customer CRM & loyalty tracking, Sales analytics & business reports, Secure online payment integration, Real-time notifications"
    },
    {
        "name": "FactoryOS AI",
        "subtitle": "Smart Manufacturing Operating System",
        "description": "FactoryOS AI is a next-generation manufacturing operating system designed to help factories digitize and optimize every stage of their operations through AI and real-time data. Centralizes production monitoring, inventory management, procurement, warehouse operations, supplier coordination, and quality control.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered production monitoring, Real-time machine & equipment tracking, Inventory & warehouse management, Procurement automation, Supplier management, Quality control & inspection workflows, Predictive maintenance alerts, Production planning & scheduling, Operational analytics & dashboards, IoT device integration, Role-based access control"
    },
    {
        "name": "MarketingOS AI",
        "subtitle": "AI-Powered Marketing Automation Platform",
        "description": "MarketingOS AI is an AI-powered marketing automation platform designed to help businesses, agencies, and brands manage their entire marketing workflow from a single intelligent workspace using advanced AI models.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered content generation, Blog & SEO article creation, Social media post generation & scheduling, Email marketing automation, AI campaign planning, Landing page copy generation, Brand asset & brand voice management, Real-time analytics dashboard, Performance insights & reporting, Multi-user collaboration"
    },
    {
        "name": "FinPilot AI",
        "subtitle": "AI-Powered Accounting Platform",
        "description": "FinPilot AI is a modern AI-powered accounting platform built to simplify financial management for businesses of all sizes. Automates bookkeeping, invoice generation, payroll management, tax calculations, expense tracking, bank reconciliation, and financial reporting.",
        "tech": "MERN Stack, Custom Web App",
        "timeline": "4-6 Months",
        "features": "AI-powered bookkeeping automation, Smart transaction categorization, Invoice & payment management, Payroll and tax automation, Expense tracking, Bank reconciliation, Financial reports & dashboards, AI-generated business insights, Secure cloud-based architecture, Responsive modern UI"
    },
]

print("Inserting projects into database...")

for project in projects:
    content = (
        f"Project: {project['name']}\n"
        f"Subtitle: {project['subtitle']}\n"
        f"Company: ITNexus (itnexus.org)\n"
        f"Description: {project['description']}\n"
        f"Technology: {project['tech']}\n"
        f"Timeline: {project['timeline']}\n"
        f"Key Features: {project['features']}\n"
        f"Q: What is {project['name']}?\n"
        f"A: {project['name']} is {project['subtitle']} developed by ITNexus. {project['description']}\n"
        f"Q: What are the features of {project['name']}?\n"
        f"A: Key features of {project['name']} include: {project['features']}\n"
        f"Q: What technology is used in {project['name']}?\n"
        f"A: {project['name']} is built using {project['tech']}.\n"
        f"Q: What projects has ITNEXUS developed?\n"
        f"A: ITNEXUS has developed {project['name']} - {project['subtitle']}."
    )
    embedding = create_embedding(content)
    store_embedding(
        content=content,
        embedding=embedding,
        metadata={
            "source_url": "https://itnexus.org/projects",
            "title": f"Project - {project['name']}",
            "type": "project"
        }
    )
    print(f"Inserted: {project['name']}")

print("\nAll projects inserted successfully!")
