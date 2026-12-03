"""Seed the Research Team site with SAMPLE placeholder content.

Usage:  python manage.py seed_research
Idempotent: re-running updates existing rows instead of duplicating
them (lookups by slug / name / username). All people, publications,
projects and courses are clearly-labelled SAMPLE data — replace them
with the real team's data before launch.
There is NO user-facing login on this site. The only account created
is the admin superuser (CHANGE before production):
  admin / admin1234 (superuser)
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from careers.models import JobOpening
from cms.models import SiteSettings
from core.models import Branch, FAQ, NewsPost
from courses.models import Course, CourseModule
from programmes.models import Programme
from research.models import Project, Publication, ResearchArea, TeamMember
from services.models import Service, ServiceCategory
from tools.models import Tool


class Command(BaseCommand):
    help = "Seed the Research Team site with sample areas, team, projects, publications, courses, news and FAQs."

    def handle(self, *args, **options):
        areas = [
            ("genomics", "Genomics & Data Analysis", "🧬", "Whole-genome, exome and variant analysis from raw reads to clear reports."),
            ("transcriptomics", "Transcriptomics", "🧪", "RNA-Seq, differential expression and single-cell analysis."),
            ("drug-discovery", "Drug Discovery & Docking", "💊", "Molecular docking, structure prediction and MD simulation."),
            ("clinical", "Clinical Bioinformatics", "🏥", "Translating genomic data into clinical insight."),
        ]
        area_objs = {}
        for i, (slug, name, icon, desc) in enumerate(areas, start=1):
            obj, _ = ResearchArea.objects.update_or_create(slug=slug, defaults={"name": name, "icon": icon, "description": desc, "order": i})
            area_objs[slug] = obj
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(areas)} research areas"))

        team = [
            ("Dr. Sample Lead", "Team Lead — Genomics", "Genomics, Variant Analysis", "sample.lead@researchteam.example", True,
             "Sample team lead. Replace with the real lead's name, role and bio before launch."),
            ("Tanvir Sample", "Computational Biologist", "Pipelines, Python, NGS", "researcher@researchteam.example", False,
             "Sample researcher — builds reproducible pipelines and teaches Python for bioinformatics."),
            ("Nusrat Sample", "Bioinformatics Trainer", "RNA-Seq, Teaching", "nusrat.sample@researchteam.example", False,
             "Sample trainer — designs hands-on courses from beginner to advanced level."),
            ("Dr. Kamrul Sample", "Clinical Bioinformatics Lead", "Clinical Genomics, Oncology", "kamrul.sample@researchteam.example", False,
             "Sample clinical lead — genomic data into clinical insight."),
            ("Ayesha Sample", "Researcher — Transcriptomics", "RNA-Seq, Single-cell", "ayesha.sample@researchteam.example", False,
             "Sample researcher — transcriptomics and single-cell analysis."),
            ("Rahim Sample", "Research Associate", "Docking, Cheminformatics", "rahim.sample@researchteam.example", False,
             "Sample associate — molecular docking and cheminformatics."),
        ]
        members = {}
        for i, (name, role, exp, email, lead, bio) in enumerate(team, start=1):
            obj, _ = TeamMember.objects.update_or_create(name=name, defaults={"role": role, "expertise": exp, "email": email, "is_lead": lead, "bio": bio, "order": i, "is_active": True})
            members[name] = obj
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(team)} sample team members"))

        projects = [
            ("plant-compounds-db", "Sample Medicinal Plant Compounds Database", "drug-discovery", "Dr. Sample Lead", "completed", 2024, True,
             "A sample curated database of medicinal plants and their phytochemical compounds.",
             "Sample project description — replace with the real project's aims, methods and results."),
            ("cancer-genomics-bd", "Sample Cancer Genomics Study", "clinical", "Dr. Kamrul Sample", "ongoing", 2025, True,
             "Sample ongoing study profiling tumour genomes to guide personalised care.",
             "Sample project description — replace with the real project's aims, methods and results."),
            ("rna-seq-atlas", "Sample RNA-Seq Expression Atlas", "transcriptomics", "Ayesha Sample", "ongoing", 2025, False,
             "A sample atlas of gene expression across tissues and conditions.",
             "Sample project description — replace with the real project's aims, methods and results."),
            ("genome-pipeline", "Sample Reproducible Genome Pipeline", "genomics", "Tanvir Sample", "completed", 2024, False,
             "A sample Nextflow pipeline for variant calling, tested end to end.",
             "Sample project description — replace with the real project's aims, methods and results."),
            ("docking-screen", "Sample Virtual Screening of Plant Compounds", "drug-discovery", "Rahim Sample", "ongoing", 2026, False,
             "Sample virtual screening of phytochemicals against a drug target.",
             "Sample project description — replace with the real project's aims, methods and results."),
        ]
        for slug, title, area, lead_name, status, year, feat, summary, desc in projects:
            Project.objects.update_or_create(slug=slug, defaults={
                "title": title, "area": area_objs[area], "lead": members[lead_name],
                "status": status, "year": year, "is_featured": feat, "summary": summary, "description": desc})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(projects)} sample projects"))

        pubs = [
            ("Sample Genomic Analysis of Local Rice Varieties", "A. Sample, B. Example, C. Demo", "Journal of Sample Genomics", 2025, "journal", "10.0000/sample.2025.001", "Sample abstract — replace with the real paper's abstract."),
            ("Sample RNA-Seq Workflow for Beginners", "N. Sample, T. Sample", "Sample Bioinformatics Education", 2024, "journal", "10.0000/sample.2024.002", "Sample abstract — replace with the real paper's abstract."),
            ("Sample Docking Study of Plant Phytochemicals", "R. Sample, K. Sample", "Sample Drug Discovery Journal", 2025, "journal", "10.0000/sample.2025.003", "Sample abstract — replace with the real paper's abstract."),
            ("Sample Clinical Variant Interpretation in Practice", "K. Sample, A. Sample", "Clinical Genomics Sample", 2024, "journal", "10.0000/sample.2024.004", "Sample abstract — replace with the real paper's abstract."),
            ("Sample Single-Cell Analysis of Immune Cells", "A. Sample, N. Sample", "Sample Cell Biology", 2026, "journal", "10.0000/sample.2026.005", "Sample abstract — replace with the real paper's abstract."),
            ("Sample Reproducible Pipelines with Nextflow", "T. Sample, R. Sample", "Proceedings of Sample Bioinformatics 2025", 2025, "conference", "10.0000/sample.2025.006", "Sample abstract — replace with the real paper's abstract."),
            ("Sample Medicinal Plants as a Drug Library", "S. Lead, R. Sample", "Sample Natural Products", 2024, "journal", "10.0000/sample.2024.007", "Sample abstract — replace with the real paper's abstract."),
            ("Sample AI Models for Protein Structure Prediction", "T. Sample, A. Sample", "bioRxiv (preprint)", 2026, "preprint", "10.0000/sample.2026.008", "Sample abstract — replace with the real paper's abstract."),
        ]
        for title, authors, journal, year, ptype, doi, abstract in pubs:
            Publication.objects.update_or_create(title=title, defaults={"authors": authors, "journal": journal, "year": year, "pub_type": ptype, "doi": doi, "abstract": abstract})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(pubs)} sample publications"))

        courses = [
            ("introduction-to-bioinformatics", "Introduction to Bioinformatics", "self-paced", "beginner", 1500, 4, 12, 24, 18, 50, "Nusrat Sample",
             "Start from zero: what bioinformatics is, how biological data works, and your first hands-on analyses.",
             "What bioinformatics is and where it is used\nBiological databases (NCBI, Ensembl, UniProt)\nSequence alignment basics (BLAST)\nYour first analysis in a Jupyter notebook",
             "No programming background needed\nA computer with internet access"),
            ("genomics-data-analysis", "Genomics Data Analysis", "online-live", "intermediate", 4500, 6, 20, 32, 24, 30, "Tanvir Sample",
             "End-to-end genomic analysis: QC, alignment, variant calling and annotation, with real datasets.",
             "FASTQ quality control (FastQC / MultiQC)\nRead alignment with BWA\nVariant calling with GATK\nAnnotation with VEP and ANNOVAR\nPublication-ready reporting",
             "Basic Linux command line\nBasic Python helpful, not required"),
            ("python-for-bioinformatics", "Python for Bioinformatics", "self-paced", "beginner", 2500, 5, 15, 28, 20, 50, "Tanvir Sample",
             "Learn Python by solving real bioinformatics problems — sequences, files, APIs and plots.",
             "Python basics through biological examples\nWorking with FASTA / FASTQ files\nBiopython for sequences and databases\nData analysis with pandas\nPlotting results with matplotlib",
             "No programming background needed"),
            ("molecular-docking-drug-discovery", "Molecular Docking & Drug Discovery", "online-live", "advanced", 6000, 6, 18, 26, 22, 25, "Rahim Sample",
             "From protein structure to drug candidate: docking, scoring and molecular dynamics, hands-on.",
             "Protein structure sources and preparation\nLigand preparation and libraries\nDocking with AutoDock Vina\nInterpreting scores and poses\nIntroduction to MD simulation",
             "Basic chemistry and biology\nFamiliarity with Linux helpful"),
            ("clinical-bioinformatics", "Clinical Bioinformatics", "offline", "advanced", 8000, 8, 24, 36, 28, 20, "Dr. Kamrul Sample",
             "Clinical-grade variant interpretation, reporting and the ethics of genomic medicine.",
             "Clinical variant classification (ACMG)\nInterpreting ClinVar and gnomAD\nWriting a clinical genomics report\nPharmacogenomics basics\nEthics, consent and data privacy",
             "Genomics Data Analysis or equivalent experience"),
            ("ngs-data-analysis", "NGS Data Analysis", "workshop", "intermediate", 3500, 2, 10, 16, 12, 40, "Ayesha Sample",
             "A focused 2-week workshop: take raw NGS reads and produce a clean, reproducible analysis.",
             "NGS data types and quality control\nRNA-Seq analysis with Salmon and DESeq2\nVisualising results: volcano plots and heatmaps\nReproducible reporting",
             "Basic Linux command line"),
        ]
        modules_data = {
            "introduction-to-bioinformatics": [
                ("What is Bioinformatics?", 5, 4, 120, "Scope, history and real applications."),
                ("Biological Databases", 6, 5, 150, "NCBI, Ensembl, UniProt — finding and reading data."),
                ("Sequence Alignment Basics", 7, 6, 180, "BLAST, alignment scores and interpretation."),
                ("Your First Analysis", 6, 3, 140, "A complete guided analysis in a notebook."),
            ],
            "genomics-data-analysis": [
                ("Data & Quality Control", 6, 5, 180, "FASTQ, FastQC and MultiQC."),
                ("Alignment", 7, 6, 200, "Reference genomes and BWA alignment."),
                ("Variant Calling", 8, 7, 220, "GATK best practices, filtering and VQSR."),
                ("Annotation & Reporting", 7, 5, 190, "VEP, ANNOVAR and the final report."),
                ("Capstone Project", 4, 1, 150, "Analyse a real sample end to end."),
            ],
            "python-for-bioinformatics": [
                ("Python Basics", 8, 6, 200, "Variables, loops, functions — with sequences."),
                ("Working with Files", 7, 5, 180, "FASTA/FASTQ parsing and writing."),
                ("Biopython", 7, 5, 190, "Sequences, databases and BLAST via Biopython."),
                ("Data & Plots", 6, 4, 170, "pandas and matplotlib for real results."),
            ],
            "molecular-docking-drug-discovery": [
                ("Structures & Targets", 6, 5, 180, "Finding and preparing protein structures."),
                ("Ligands & Libraries", 6, 5, 170, "Preparing compounds for docking."),
                ("Docking with AutoDock Vina", 8, 7, 220, "Running, scoring and visualising docking."),
                ("Beyond Docking: MD Basics", 6, 5, 200, "Molecular dynamics in outline, with a demo."),
            ],
            "clinical-bioinformatics": [
                ("Clinical Genomics Foundations", 8, 6, 200, "Genomes in the clinic, evidence and guidelines."),
                ("Variant Classification", 9, 7, 220, "ACMG rules applied to real cases."),
                ("Databases & Reporting", 8, 6, 200, "ClinVar, gnomAD and writing the report."),
                ("Pharmacogenomics & Ethics", 7, 5, 190, "Drug-gene interactions, consent and privacy."),
                ("Case Studies", 4, 4, 160, "Guided review of real-style clinical cases."),
            ],
            "ngs-data-analysis": [
                ("NGS Data & QC", 6, 5, 180, "Read types, quality and trimming."),
                ("RNA-Seq Analysis", 6, 4, 190, "Salmon, DESeq2 and differential expression."),
                ("Visualisation & Reporting", 4, 3, 150, "Volcano plots, heatmaps and a clean report."),
            ],
        }
        for slug, name, ctype, level, price, weeks, hours, videos, lessons, seats, instructor, desc, learn, req in courses:
            course, _ = Course.objects.update_or_create(slug=slug, defaults={
                "name": name, "course_type": ctype, "level": level, "price_bdt": price,
                "duration_weeks": weeks, "duration_hours": hours, "total_videos": videos,
                "total_lessons": lessons, "seats": seats, "instructor": members[instructor],
                "description": desc, "what_you_learn": learn, "requirements": req, "is_published": True})
            for i, (title, lc, vc, mins, summary) in enumerate(modules_data[slug], start=1):
                CourseModule.objects.update_or_create(course=course, order=i, defaults={
                    "title": title, "lessons_count": lc, "videos_count": vc,
                    "duration_minutes": mins, "summary": summary})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(courses)} sample courses with modules"))

        news = [
            ("sample-workshop-ngs", "Sample NGS Workshop — Registrations Open", "Registrations are open for our sample 2-week NGS Data Analysis workshop. Replace this news item with a real announcement before launch.",
             "Full sample news text — replace with a real announcement before launch.", 0),
            ("sample-new-course-clinical", "New Sample Course: Clinical Bioinformatics", "Our new sample Clinical Bioinformatics course is now open for enrollment. Replace this news item with a real announcement before launch.",
             "Full sample news text — replace with a real announcement before launch.", 7),
            ("sample-team-publication", "Sample Team Publication in 2026", "A sample team paper on single-cell analysis was published this month. Replace this news item with a real announcement before launch.",
             "Full sample news text — replace with a real announcement before launch.", 14),
        ]
        for slug, title, excerpt, content, days_ago in news:
            NewsPost.objects.update_or_create(slug=slug, defaults={
                "title": title, "excerpt": excerpt, "content": content,
                "published_at": timezone.now() - timezone.timedelta(days=days_ago), "is_published": True})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(news)} sample news posts"))

        faqs = [
            ("Do I need a programming background to join a course?", "No. Beginner courses start from zero. Intermediate and advanced courses list their prerequisites on the course page."),
            ("How do I pay for a course?", "Payment is manual/offline for now — enroll on the site, then the team confirms your enrollment after payment. No online payment gateway is integrated."),
            ("Will I get a certificate?", "Yes — a certificate of completion is issued for courses you finish. Ask the team for details for a specific course."),
            ("Can I join a research project as a student?", "Yes, students can express interest through the contact form. The team reviews applications for open projects."),
            ("Where is the team based?", "Bangladesh. Courses run online, self-paced, or offline as listed on each course page."),
        ]
        for i, (q, a) in enumerate(faqs, start=1):
            FAQ.objects.update_or_create(question=q, defaults={"answer": a, "order": i})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(faqs)} FAQs"))

        # --- v3: services (12 sample services across 11 categories) ---
        categories = [
            ("proteomics", "Proteomics Data Analysis", 1),
            ("cadd", "Advanced Computer-Aided Drug Design", 2),
            ("md-simulation", "Advanced Molecular Dynamics Simulation", 3),
            ("docking", "Precision Molecular Docking & Virtual Screening", 4),
            ("quantum", "Quantum Chemical (DFT) & Pharmacokinetic Profiling", 5),
            ("systems-biology", "Systems Biology & Network Pharmacology", 6),
            ("genome-sequencing", "Genome Sequencing Data Analysis", 7),
            ("metagenomics", "Metagenomics", 8),
            ("transcriptomics", "Transcriptomics", 9),
            ("immunoinformatics", "Immunoinformatics", 10),
            ("ml-ai", "ML & AI Data Analysis", 11),
            ("clinical-bioinformatics", "Clinical Bioinformatics", 12),
        ]
        cat_objs = {}
        for slug, name, order in categories:
            obj, _ = ServiceCategory.objects.update_or_create(
                slug=slug, defaults={"name": name, "order": order})
            cat_objs[slug] = obj
        services = [
            ("proteomics-data-analysis", "Proteomics Data Analysis", "proteomics",
             "Sample proteomics service: protein identification and quantification from mass-spectrometry data.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Share raw data and study design\nQuality control and preprocessing\nProtein identification and quantification\nStatistical analysis and reporting",
             "MaxQuant\nProteome Discoverer\nPerseus",
             "Protein identification report\nQuantification tables\nPublication-ready figures",
             "Label-free and labelled quantification\nDifferential abundance analysis\nPathway enrichment",
             "How long does a proteomics analysis take? | Typically 2–4 weeks depending on sample numbers. | What data do I need to send? | Raw mass-spectrometry files and a sample sheet."),
            ("computer-aided-drug-design", "Advanced Computer-Aided Drug Design", "cadd",
             "Sample CADD service: from target to candidate, with docking, screening and ADMET checks.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Define the target and screening library\nPrepare protein and ligand structures\nDock and score candidates\nShortlist and validate hits",
             "AutoDock Vina\nRDKit\nOpenBabel",
             "Ranked hit list with scores\nBinding-pose figures\nADMET summary",
             "Structure-based and ligand-based design\nPharmacophore modelling\nADMET profiling",
             "Can you screen my own compound library? | Yes — send the library in SDF or SMILES format. | Do you run MD on the hits? | Yes, as a follow-up service."),
            ("protein-ligand-md-simulation", "Protein-Ligand MD Simulation", "md-simulation",
             "Sample MD service: protein-ligand simulations up to 1000ns with RMSD, RMSF, Rg, SASA and MM-PBSA/MM-GBSA analysis.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Prepare the complex and force field\nEquilibration and production run\nTrajectory analysis (RMSD / RMSF / Rg / SASA)\nBinding free-energy estimation",
             "GROMACS\nAMBER\nYASARA\nNAMD\nDesmond",
             "Trajectory analysis plots\nMM-PBSA / MM-GBSA energies\nFull simulation report",
             "Simulations up to 1000ns\nRMSD, RMSF, Rg and SASA\nMM-PBSA and MM-GBSA",
             "How long can a simulation run? | Up to 1000ns in this sample service — confirm the real limit. | Which force fields do you use? | The standard force fields for the chosen engine."),
            ("protein-protein-md-simulation", "Protein-Protein MD Simulation", "md-simulation",
             "Sample MD service: protein-protein complex stability and interface dynamics over long trajectories.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Prepare the complex\nEquilibration and production run\nInterface and stability analysis\nReport and figures",
             "GROMACS\nAMBER\nDesmond",
             "Stability and interface analysis\nTrajectory plots\nFull simulation report",
             "Complex stability analysis\nInterface residue dynamics\nLong-trajectory support",
             "Can you model a complex I only have as separate structures? | Ask the team — docking plus MD may be needed first. | What do I receive? | Analysis plots and a written report."),
            ("vaccine-md-simulation", "Vaccine MD Simulation", "md-simulation",
             "Sample MD service: stability analysis of vaccine constructs and their complexes.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Prepare the vaccine construct\nRun equilibration and production\nAnalyse stability and binding\nReport results",
             "GROMACS\nAMBER",
             "Stability analysis\nBinding analysis\nFull simulation report",
             "Vaccine construct stability\nComplex dynamics\nPublication-ready figures",
             "Is this for a designed vaccine candidate? | Yes — this sample service supports designed constructs. | How long does it take? | Depends on system size; ask for a quote."),
            ("molecular-docking-virtual-screening", "Precision Molecular Docking & High-Throughput Virtual Screening", "docking",
             "Sample docking service: precise docking and high-throughput virtual screening of large libraries.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Prepare target and library\nDock and score\nShortlist top poses\nValidate and report",
             "AutoDock Vina\nSmina\nGNINA",
             "Ranked compound list\nTop binding poses\nScreening report",
             "High-throughput screening\nPrecise pose prediction\nInteraction analysis",
             "How many compounds can you screen? | Large libraries are supported — confirm the real limit with the team. | Do you validate the poses? | Yes, with re-docking and interaction analysis."),
            ("dft-pharmacokinetic-profiling", "Quantum Chemical (DFT) & Pharmacokinetic Profiling", "quantum",
             "Sample service: DFT-based quantum chemical analysis plus pharmacokinetic (ADMET) profiling of candidates.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Optimise the molecular geometry\nCompute electronic properties\nRun ADMET profiling\nReport and interpret",
             "Gaussian\nORCA\nSwissADME",
             "DFT property report\nADMET profile\nInterpretation summary",
             "Geometry optimisation\nHOMO–LUMO and reactivity descriptors\nADMET and drug-likeness",
             "What does DFT add over docking? | Electronic-level insight into reactivity and binding. | Is ADMET included? | Yes, in this sample service."),
            ("systems-biology-network-pharmacology", "Systems Biology & Network Pharmacology", "systems-biology",
             "Sample service: network analysis linking drugs, targets and pathways.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Collect targets and pathways\nBuild the interaction network\nAnalyse hubs and modules\nReport drug–target insights",
             "Cytoscape\nSTRING\nKEGG",
             "Network figures\nHub and module analysis\nWritten report",
             "Drug–target networks\nPathway enrichment\nMulti-target analysis",
             "Can you work from my gene list? | Yes — a gene or target list is enough to start. | What do I receive? | Network figures and a written interpretation."),
            ("genome-sequencing-data-analysis", "Genome Sequencing Data Analysis", "genome-sequencing",
             "Sample service: raw data QC, read mapping, genome assembly, comparative and population genomics, AMR analysis.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Raw data QC\nRead mapping or assembly\nVariant or comparative analysis\nReport with figures",
             "FastQC\nBWA\nSPAdes\nGATK",
             "QC report\nVariant calls / assembly\nComparative analysis report",
             "Raw Data QC\nRead Mapping\nGenome Assembly\nComparative Genomics\nPopulation Genomics\nAMR Analysis",
             "Which sequencing platforms are supported? | Short-read data is supported in this sample service — ask about others. | Do you handle AMR analysis? | Yes, as part of this service."),
            ("metagenomics-analysis", "Metagenomics Analysis", "metagenomics",
             "Sample service: 16S/ITS amplicon, shotgun, clinical and environmental metagenomics, AMR and viral analysis.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "QC and preprocessing\nTaxonomic profiling\nFunctional analysis\nReport with figures",
             "QIIME 2\nKraken2\nMetaPhlAn",
             "Taxonomic profiles\nDiversity analysis\nFunctional report",
             "16S / ITS Amplicon\nShotgun Metagenomics\nClinical & Human Microbiome\nEnvironmental & Agricultural\nAMR & Pathogen Virulence\nViral Metagenomics\nMAG",
             "Amplicon or shotgun — which should I choose? | Amplicon for community profiling, shotgun for function — the team can advise. | Do you do MAG? | Yes, metagenome-assembled genomes are included in this sample service."),
            ("transcriptomics-analysis", "Transcriptomics Analysis", "transcriptomics",
             "Sample service: bulk and single-cell RNA-Seq with differential expression analysis.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "QC and preprocessing\nQuantification\nDifferential expression\nPathway analysis and report",
             "Salmon\nDESeq2\nSeurat",
             "Expression tables\nDifferential expression results\nPathway figures",
             "Bulk RNA-Seq\nSingle-cell RNA-Seq\nDifferential Expression",
             "Bulk or single-cell — which fits my question? | Bulk for group comparisons, single-cell for cell-level detail. | What do I receive? | Expression tables, results and figures."),
            ("immunoinformatics-vaccine-design", "Immunoinformatics & Vaccine Candidate Design", "immunoinformatics",
             "Sample service: epitope prediction, MHC binding analysis and vaccine candidate design.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Select the antigen\nPredict epitopes and MHC binding\nDesign and evaluate the construct\nReport",
             "IEDB tools\nNetMHCpan\nVaxiJen",
             "Epitope predictions\nMHC binding results\nVaccine construct design",
             "Epitope Prediction\nMHC Binding\nVaccine Candidate Design",
             "Is the candidate ready for the lab? | No — this is a computational design; lab validation is still needed. | What do I receive? | Predictions and a construct design report."),
            ("ml-ai-data-analysis", "ML & AI Data Analysis", "ml-ai",
             "Sample service: custom algorithms, pipelines, software tools, ML models and cloud deployment for biological data.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Define the problem and data\nBuild and validate the model\nDeploy the pipeline\nDocument and hand over",
             "Python\nscikit-learn\nPyTorch",
             "Trained model and code\nValidation report\nDeployment notes",
             "Custom Algorithms\nPipeline Development\nSoftware Tools\nML Models\nCloud Deployment",
             "Do you build custom tools? | Yes — pipelines and software tools are part of this sample service. | Can the model run in the cloud? | Yes, cloud deployment is included."),
            ("clinical-bioinformatics-service", "Clinical Bioinformatics", "clinical-bioinformatics",
             "Sample service: clinical-grade variant interpretation and genomic reporting support.",
             "Sample service description — replace with the real service scope, methods and turnaround before launch.",
             "Receive the clinical data\nVariant calling and annotation\nClinical interpretation\nReport",
             "GATK\nVEP\nClinVar",
             "Annotated variant list\nClinical interpretation\nReport",
             "Clinical variant interpretation\nACMG-style classification\nGenomic reporting support",
             "Is this a diagnostic service? | No — this sample service is analysis support, not a clinical diagnosis. | Who is it for? | Clinicians and researchers with genomic data."),
        ]
        for slug, name, cat, short, desc, wf, tools_, deliv, feats, faq in services:
            Service.objects.update_or_create(slug=slug, defaults={
                "name": name, "category": cat_objs[cat], "short_description": short,
                "description": desc, "workflow_steps": wf, "tools_used": tools_,
                "deliverables": deliv, "features": feats, "faq": faq, "is_published": True})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(services)} sample services in {len(categories)} categories"))

        # --- v3: tools (3 sample tools; no fake downloads) ---
        tools_data = [
            ("sample-dockpro", "DockPro (Sample)", "1.3.2", "Molecular Docking",
             "Sample docking tool inspired by DawnDock: molecular docking for Windows, free for research, with five docking engines.",
             "Five docking engines (sample list)\nDocking for Windows\nFree for research use\nSample result viewer",
             "Windows", "Request access below — the team will share the real tool. This sample entry has no real download.",
             Tool.STATUS_DOWNLOAD_SAMPLE),
            ("protein-protein-md-tool", "Protein-Protein MD Tool (Sample)", "1.0.0", "MD Simulation",
             "Sample tool for setting up and analysing protein-protein molecular dynamics simulations.",
             "Complex setup helper\nTrajectory analysis\nInterface reporting",
             "Windows, Linux", "Request access below — the team will share the real tool.",
             Tool.STATUS_REQUEST),
            ("ligand-protein-md-tool", "Ligand-Protein MD Tool (Sample)", "1.0.0", "MD Simulation",
             "Sample tool for setting up and analysing ligand-protein molecular dynamics simulations.",
             "Ligand preparation helper\nTrajectory analysis\nBinding free-energy summary",
             "Windows, Linux", "Request access below — the team will share the real tool.",
             Tool.STATUS_REQUEST),
        ]
        for slug, name, version, category, desc, feats, platform, how_to, status in tools_data:
            Tool.objects.update_or_create(slug=slug, defaults={
                "name": name, "version": version, "category": category,
                "description": desc, "features": feats, "platform": platform,
                "how_to": how_to, "status": status, "is_published": True})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(tools_data)} sample tools"))

        # --- v3: programmes (IBAI-style + BSDS) ---
        programmes = [
            ("basic-to-advanced-bioinformatics", "Basic-to-Advanced Bioinformatics", "short-course",
             "Sample programme: bioinformatics from the basics to advanced analysis, hands-on.", "8 weeks", 4000),
            ("cadd-a-to-z", "CADD A to Z", "short-course",
             "Sample 4-day programme: computer-aided drug design from A to Z.", "4 days", 5500),
            ("vaccine-design-a-to-z", "Vaccine Design A to Z", "short-course",
             "Sample 4-day programme: vaccine design from A to Z.", "4 days", 5500),
            ("ngs-data-analysis-online", "NGS Data Analysis (Online)", "online-training",
             "Sample online training: NGS data analysis from raw reads to results.", "4 weeks", 4000),
            ("ngs-data-analysis-offline", "NGS Data Analysis (Offline)", "offline-training",
             "Sample offline training: NGS data analysis in person, hands-on.", "2 weeks", 5500),
            ("research-internship", "Research Internship", "internship",
             "Sample internship: join the team on a real research project.", "3 months", None),
            ("thesis-support", "Thesis Support", "thesis-support",
             "Sample thesis support: help with analysis, methods and figures for your thesis.", "As needed", None),
            ("on-campus-seminar", "On-Campus Seminar", "bsds-seminar",
             "Sample BSDS item: an on-campus seminar spreading computational biology literacy.", "1 day", None),
            ("campus-coordinator", "Campus Coordinator", "bsds-coordinator",
             "Sample BSDS item: become a recognised coordinator of bioinformatics activities at your institution.", "1 semester", None),
            ("research-talk", "Research Talk", "bsds-talk",
             "Sample BSDS item: host or join a cutting-edge research talk.", "1 day", None),
            ("collaboration", "Collaboration", "bsds-collaboration",
             "Sample BSDS item: spearhead the bioinformatics movement on your campus.", "Ongoing", None),
        ]
        for slug, name, kind, desc, duration, fee in programmes:
            Programme.objects.update_or_create(slug=slug, defaults={
                "name": name, "kind": kind, "description": desc,
                "duration": duration, "fee_bdt": fee, "is_published": True})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(programmes)} sample programmes"))

        # --- v3: branches (SAMPLE placeholder addresses) ---
        branches = [
            ("dhaka-branch", "Dhaka Branch", "Dhaka",
             "Sample address, Dhaka, Bangladesh (placeholder — replace with the real address before launch).",
             "01XXX-XXXXXX (sample)", "dhaka@researchteam.example", "Sat–Thu, 9:00 AM – 6:00 PM"),
            ("chittagong-branch", "Chittagong Branch", "Chittagong",
             "Sample address, Chittagong, Bangladesh (placeholder — replace with the real address before launch).",
             "01XXX-XXXXXX (sample)", "chittagong@researchteam.example", "Sat–Thu, 9:00 AM – 6:00 PM"),
        ]
        for slug, name, city, address, phone, email, hours in branches:
            Branch.objects.update_or_create(slug=slug, defaults={
                "name": name, "city": city, "address": address,
                "phone": phone, "email": email, "hours": hours})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(branches)} sample branches"))

        # --- v3: careers (3 SAMPLE openings, future deadlines) ---
        today = timezone.now().date()
        jobs = [
            ("bioinformatics-research-associate-sample", "Bioinformatics Research Associate (Sample)", "Research", "Dhaka", "Full-time", 2,
             today + timezone.timedelta(days=90),
             "Sample opening: join the team as a research associate working on genomics and transcriptomics projects.",
             "BSc/MSc in CSE, Bioinformatics or a related subject\nBasic Linux and Python\nWillingness to learn NGS analysis"),
            ("computational-biology-intern-sample", "Computational Biology Intern (Sample)", "Training", "Dhaka", "Internship", 3,
             today + timezone.timedelta(days=60),
             "Sample opening: a 3-month internship for students who want hands-on bioinformatics experience.",
             "Student in CSE, Biology or a related subject\nBasic programming helpful, not required\nAvailable at least 3 days a week"),
            ("course-trainer-bioinformatics-sample", "Course Trainer — Bioinformatics (Sample)", "Education", "Chittagong", "Part-time", 1,
             today + timezone.timedelta(days=45),
             "Sample opening: teach hands-on bioinformatics courses, online and offline.",
             "Strong bioinformatics fundamentals\nTeaching experience preferred\nGood communication in Bangla and English"),
        ]
        for slug, title, dept, loc, jtype, vac, deadline, desc, req in jobs:
            JobOpening.objects.update_or_create(slug=slug, defaults={
                "title": title, "department": dept, "location": loc, "job_type": jtype,
                "vacancy": vac, "deadline": deadline, "description": desc,
                "requirements": req, "is_open": True})
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(jobs)} sample job openings"))

        admin, created = User.objects.get_or_create(
            username="admin", defaults={"email": "admin@researchteam.example", "is_superuser": True, "is_staff": True})
        if created:
            admin.set_password("admin1234")
            admin.save()
        self.stdout.write(self.style.SUCCESS("Admin user ready: admin/admin1234 (CHANGE before production)"))

        # --- v4: site settings singleton (CMS). get_or_create on purpose:
        # re-running the seed must NOT overwrite edits the admin made
        # in /admin/ (hero text, logo, footer, ...). Only a missing row
        # is created, with the exact v3 defaults.
        settings, created = SiteSettings.objects.get_or_create(
            pk=1, defaults=SiteSettings.defaults_dict())
        if created:
            self.stdout.write(self.style.SUCCESS("Seeded site settings (CMS singleton, v3 defaults)"))
        else:
            self.stdout.write("Site settings already exist — left untouched")
        self.stdout.write(self.style.SUCCESS("Done. Run: python manage.py runserver"))
