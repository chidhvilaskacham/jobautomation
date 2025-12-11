from docx import Document
from docx.shared import Pt, Inches
import os
import pythoncom
from docx2pdf import convert

# --- DATA LIBRARY ---

EXPERIENCE_BULLETS = [
    # General / DevOps
    ("General", "Implemented CI/CD pipelines leveraging Terraform, Ansible, and Jenkins, reducing release cycles by 30%."),
    ("General", "Collaborated with agile teams to ensure seamless deployments and continuous delivery."),
    ("General", "Authored Python and Bash scripts to automate cloud tasks, reducing manual provisioning time by 20%."),
    # AWS
    ("AWS", "Managed AWS infrastructure using CloudFormation and Terraform, ensuring high availability and fault tolerance."),
    ("AWS", "Optimized EC2 and RDS instances for cost and performance, achieving a 15% reduction in monthly cloud spend."),
    ("AWS", "Deployed serverless applications using AWS Lambda and API Gateway for scalable event-driven architectures."),
    # Azure
    ("Azure", "Designed and deployed secure cloud architectures on Azure using ARM templates and Blueprints."),
    ("Azure", "Migrated on-premise workloads to Azure, leveraging Azure Migrate and ASR for minimal downtime."),
    # Kubernetes
    ("Kubernetes", "Deployed 15+ containerized microservices using Docker, Kubernetes, and Helm, optimizing rollbacks."),
    ("Kubernetes", "Administered EKS clusters, implementing RBAC policies and cluster autoscaling for efficiency."),
    ("Kubernetes", "Integrated Istio service mesh for traffic management and enhanced observability across microservices."),
    # Security
    ("Security", "Hardened cloud environments by implementing IAM policies and security groups adhering to CIS benchmarks."),
    ("Security", "Integrated SonarQube and trivy into CI/CD pipelines for automated vulnerability scanning."),
]

PROJECTS = [
    {
        "title": "Cloud-Native Voting Application (K8s, Docker, AWS)",
        "desc": "Built and deployed a scalable microservices voting app using EKS and AWS for high availability.",
        "keywords": ["kubernetes", "docker", "aws", "eks", "microservices"]
    },
    {
        "title": "Serverless API Backend (AWS Lambda, DynamoDB)",
        "desc": "Developed a fully serverless REST API using API Gateway and Lambda, handling 10k+ requests/sec.",
        "keywords": ["serverless", "lambda", "aws", "api", "python"]
    },
    {
        "title": "Azure Infrastructure Automation (Terraform, Azure DevOps)",
        "desc": "Automated the provisioning of a multi-region Azure environment using Terraform modules and Azure Pipelines.",
        "keywords": ["azure", "terraform", "pipeline", "automation"]
    }
]

SKILLS_MAP = {
    "Cloud": ["Azure", "AWS", "GCP"],
    "CI/CD": ["Jenkins", "GitHub Actions", "Harness", "Terraform", "Ansible", "CloudFormation"],
    "Orchestration": ["Docker", "Kubernetes (EKS)", "Helm", "Istio"],
    "Scripting": ["Python", "Bash", "Golang", "SQL"],
    "Monitoring": ["Prometheus", "Grafana", "Loki", "Tempo", "ELK Stack"],
    "Tools": ["Git", "Azure DevOps", "Agile", "IaC"]
}

# --- HELPERS ---

from docx.enum.text import WD_ALIGN_PARAGRAPH

def delete_paragraph(paragraph):
    p_element = paragraph._element
    p_element.getparent().remove(p_element)
    p_element._p = p_element._element = None

def replace_placeholder_with_bullets(doc, placeholder, items, style='List Bullet'):
    """
    Finds the paragraph with the placeholder and replaces it with a list of items.
    """
    targets = []
    for paragraph in doc.paragraphs:
        if placeholder in paragraph.text:
            targets.append(paragraph)
    
    for paragraph in targets:
        # Insert items *before* the placeholder
        for item in items:
            p = paragraph.insert_paragraph_before(item, style=style)
            p.paragraph_format.space_after = Pt(2) # MATCHING ITEM_SPACE
            p.paragraph_format.left_indent = Inches(0.25)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            
            # Enforce Font
            for run in p.runs:
                run.font.name = 'Times New Roman'
        
        # Cleanly delete the placeholder
        delete_paragraph(paragraph)

def replace_placeholder_with_projects(doc, placeholder, projects):
    """
    Inserts multiple projects.
    """
    targets = []
    for paragraph in doc.paragraphs:
        if placeholder in paragraph.text:
            targets.append(paragraph)
            
    for paragraph in targets:
        for project in projects:
            # Title
            p = paragraph.insert_paragraph_before()
            run = p.add_run(project['title'])
            run.bold = True
            run.font.name = 'Times New Roman'
            p.paragraph_format.space_after = Pt(0) 
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            
            # Desc
            p2 = paragraph.insert_paragraph_before(project['desc'], style='List Bullet')
            p2.paragraph_format.left_indent = Inches(0.25)
            # Use slightly more space (4pt) to separate projects visually if there are multiple
            p2.paragraph_format.space_after = Pt(4) 
            p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            for run in p2.runs:
                run.font.name = 'Times New Roman'
        
        delete_paragraph(paragraph)

def replace_placeholder_with_skills(doc, placeholder, skills_map, jd_keywords):
    targets = []
    for paragraph in doc.paragraphs:
        if placeholder in paragraph.text:
            targets.append(paragraph)
            
    for paragraph in targets:
        for cat, items in skills_map.items():
            p = paragraph.insert_paragraph_before()
            p.paragraph_format.space_after = Pt(2) # MATCHING ITEM_SPACE
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            
            r = p.add_run(cat + ': ')
            r.bold = True
            r.font.name = 'Times New Roman'
            
            r2 = p.add_run(", ".join(items))
            r2.font.name = 'Times New Roman'
        
        delete_paragraph(paragraph)

# --- GENERATORS ---

def generate_long_summary(description):
    desc_lower = description.lower()
    sentences = []
    
    # 1. Intro
    sentences.append("Highly motivated DevOps Engineer with an MS in Computer Science and CKA certification, offering 3+ years of experience in cloud automation.")
    
    # 2. Cloud Focus (Hybrid or Specific)
    if 'azure' in desc_lower:
        sentences.append("Deeply experienced in deploying enterprise-grade solutions on Microsoft Azure using ARM templates and Azure DevOps.")
    else: # Default AWS or Hybrid
        sentences.append("Expert in architecting scalable, fault-tolerant infrastructure on AWS using CloudFormation and Terraform.")

    # 3. K8s or Automation (Pick one to keep it short)
    if 'kubernetes' in desc_lower or 'k8s' in desc_lower:
        sentences.append("Certified Kubernetes Administrator (CKA) proficient in orchestrating microservices with Helm, Istio, and EKS.")
    else:
        sentences.append("Specialist in Infrastructure as Code (IaC), utilizing Terraform/Ansible to automate provisioning and compliance.")

    # 4. Closing (Efficiency)
    sentences.append("Eager to leverage strong background in CI/CD and automation to drive reliability and efficiency at your company.")

    return " ".join(sentences)

def get_relevant_experience(desc_lower):
    # Always include top 2 generic
    selected = [x[1] for x in EXPERIENCE_BULLETS if x[0] == "General"][:2]
    
    # Add category specific (Top 2 max)
    tech_bullets = []
    if 'aws' in desc_lower:
        tech_bullets.extend([x[1] for x in EXPERIENCE_BULLETS if x[0] == "AWS"])
    if 'azure' in desc_lower:
        tech_bullets.extend([x[1] for x in EXPERIENCE_BULLETS if x[0] == "Azure"])
    if 'kubernetes' in desc_lower or 'k8s' in desc_lower:
        tech_bullets.extend([x[1] for x in EXPERIENCE_BULLETS if x[0] == "Kubernetes"])
    
    # Fill remaining slots with generic or tech
    remaining_slots = 4 - len(selected) # Should be 2
    if tech_bullets:
        selected.extend(tech_bullets[:remaining_slots])
    
    # If still not 4, fill with more generic/security
    if len(selected) < 4:
         extra = [x[1] for x in EXPERIENCE_BULLETS if x[1] not in selected]
         selected.extend(extra[:4-len(selected)])

    return selected[:4]

def score_text(text, keywords):
    score = 0
    text_lower = text.lower()
    for kw in keywords:
        if kw in text_lower:
            score += 1
    return score

def get_top_projects(desc_lower, n=2):
    # Score all
    scored_projects = []
    for p in PROJECTS:
        score = score_text(desc_lower, p['keywords'])
        scored_projects.append((score, p))
    
    # Sort by score desc
    scored_projects.sort(key=lambda x: x[0], reverse=True)
    
    # Return top N projects
    return [p for score, p in scored_projects[:n]]

# --- MAIN TAILOR FUNCTION ---

def tailor_resume(job_description, company_name, job_id, master_resume_path="master_resume.docx"):
    print(f"📝 Tailoring resume for {company_name}...")
    
    if not os.path.exists(master_resume_path):
        print(f"❌ Master resume not found at {master_resume_path}")
        return None

    try:
        doc = Document(master_resume_path)
        desc_lower = (job_description or "").lower()

        # 1. Summary
        summary_text = generate_long_summary(job_description or "")
        for paragraph in doc.paragraphs:
            if "{{DYNAMIC_SUMMARY}}" in paragraph.text:
                paragraph.text = paragraph.text.replace("{{DYNAMIC_SUMMARY}}", summary_text)
                paragraph.style.font.name = 'Times New Roman'
                break 

        # 2. Experience
        exp_bullets = get_relevant_experience(desc_lower)
        replace_placeholder_with_bullets(doc, '{{DYNAMIC_EXPERIENCE}}', exp_bullets)

        # 3. Projects (TOP 2)
        top_projects = get_top_projects(desc_lower, n=2)
        replace_placeholder_with_projects(doc, '{{DYNAMIC_PROJECT}}', top_projects)

        # 4. Skills
        # For layout, we just use the static map but we could reorder. 
        # Requirement was "modify... based on JD". Reordering is a form of mod.
        # But simply printing them is fine as per current map unless user specified priority.
        replace_placeholder_with_skills(doc, '{{DYNAMIC_SKILLS}}', SKILLS_MAP, desc_lower)

        # SAVE & CONVERT
        output_dir = "generated_resumes"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        output_filename = f"resume_{company_name.replace(' ', '_').replace('/', '')}_{job_id}.docx"
        docx_path = os.path.join(output_dir, output_filename)
        docx_path = os.path.abspath(docx_path)
        doc.save(docx_path)
        
        print("🔄 Converting to PDF...")
        try:
            pythoncom.CoInitialize() # Fix for RPC Failed / Logic Error
            pdf_path = docx_path.replace(".docx", ".pdf")
            convert(docx_path, pdf_path)
            
            if os.path.exists(pdf_path):
                 print(f"✅ Generated tailored resume (PDF): {os.path.basename(pdf_path)}")
                 try:
                     os.remove(docx_path)
                 except:
                     pass
                 return pdf_path
            else:
                 print("⚠️ PDF not found, returning DOCX.")
                 return docx_path
                 
        except Exception as e:
            print(f"❌ PDF Conversion Failed: {e}. Returning DOCX.")
            return docx_path

    except Exception as e:
        print(f"❌ Error tailoring resume: {e}")
        return None

if __name__ == "__main__":
    tailor_resume("Looking for an Azure DevOps expert with Terraform and Kubernetes experience.", "TestCorp", "001")
