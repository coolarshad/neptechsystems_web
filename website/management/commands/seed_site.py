"""Create the site's pages with starter content.

Safe to run again: pages that already exist (matched by slug) are left alone,
so edits made in the Wagtail admin are never overwritten.
"""
import datetime

from django.core.management.base import BaseCommand
from wagtail.models import Page, Site

from website.models import (
    BlogIndexPage,
    BlogPostPage,
    ContactPage,
    HomePage,
    ProductIndexPage,
    ProductPage,
    ServiceIndexPage,
    ServicePage,
    SiteSettings,
    StandardPage,
)


def feats(*items):
    return [{"type": "feature", "value": {"icon": i, "title": t, "text": x}} for i, t, x in items]


def steps(*items):
    return [{"type": "step", "value": {"title": t, "text": x}} for t, x in items]


def faqs(*items):
    return [{"type": "faq", "value": {"question": q, "answer": f"<p>{a}</p>"}} for q, a in items]


def bullets(*items):
    return [{"type": "item", "value": i} for i in items]


def body(*parts):
    """('h', text) heading · ('p', html) paragraph · ('cta', title, text, button, link)"""
    out = []
    for part in parts:
        kind = part[0]
        if kind == "h":
            out.append({"type": "heading", "value": part[1]})
        elif kind == "p":
            out.append({"type": "paragraph", "value": part[1]})
        elif kind == "cta":
            out.append(
                {
                    "type": "cta",
                    "value": {"title": part[1], "text": part[2], "button_text": part[3], "button_link": part[4]},
                }
            )
    return out


# --------------------------------------------------------------------------- content

HOME = dict(
    title="Home",
    slug="home",
    seo_title="NepTech Systems | Business software for traders, dealers and SMEs",
    search_description=(
        "NepTech Systems builds PetroDesk for petrochemical traders, DealerDesk for vehicle dealers, "
        "CarbonLedger for SME carbon reporting, and custom software for businesses that need their own."
    ),
    hero_eyebrow="Software products & custom development",
    hero_title="Software that fits your business, <em>not the other way round</em>",
    hero_text=(
        "We build focused business software for industries that generic ERPs serve badly: petrochemical "
        "trading, vehicle dealerships and SME sustainability reporting. And when nothing off the shelf fits, "
        "we build it for you."
    ),
    hero_primary_text="Explore products",
    hero_secondary_text="Book a free demo",
    stats=[
        {"type": "stat", "value": {"value": "3", "label": "industry products"}},
        {"type": "stat", "value": {"value": "101", "label": "trade features in PetroDesk"}},
        {"type": "stat", "value": {"value": "EN · DE", "label": "CarbonLedger languages"}},
        {"type": "stat", "value": {"value": "1 day", "label": "reply to every enquiry"}},
    ],
    products_title="Products built for real operations",
    products_intro=(
        "Each product is built around the documents, rules and approvals of one industry, "
        "so it works the way your team already works."
    ),
    why_title="Why businesses choose NepTech",
    why=feats(
        ("layers", "Made for one trade, not every trade",
         "Landed cost per MT, BS dates and 13% VAT, Scope 2 market-based factors. The details your industry "
         "lives by are built in, not bolted on."),
        ("lock", "Your data, kept apart",
         "Each company's records are separated inside the database itself, not only in the application code. "
         "A missed filter can't show your data to anyone else."),
        ("shield", "Controls you can trust",
         "Approvals, two-person checks, locked invoices and full change history. Mistakes get caught, "
         "and every number can be traced."),
        ("cloud", "Works in any browser",
         "Nothing to install. Your team signs in from the office, the warehouse or the workshop, "
         "on a laptop or a phone."),
        ("users", "Talk to the people who build it",
         "No call centre. Your questions go to the engineers who wrote the software."),
        ("wallet", "Clear, simple pricing",
         "Plans priced by the number of people who sign in, with every feature included. "
         "No surprise modules."),
    ),
    process_title="From first call to go-live",
    process=steps(
        ("Tell us how you work", "A short call about your business, your current tools and what's slowing you down."),
        ("See it with your data", "A live demo set up around your products, documents and approvals."),
        ("Set up and train", "We load your master data, configure roles and train your team."),
        ("Grow with support", "Direct support from the team, plus regular updates shaped by our users."),
    ),
    faqs=faqs(
        ("What does NepTech Systems do?",
         "We make business software. We have three products: PetroDesk for specialty petrochemical traders, "
         "DealerDesk for vehicle dealers, and CarbonLedger for SME carbon accounting and VSME reporting. "
         "We also build custom software for companies whose needs don't fit an off-the-shelf product."),
        ("Can your products be customised for my company?",
         "Yes. Roles, approvals, document numbering, taxes and currencies are settings in every product. "
         "When you need something more, we can build it as part of a custom software project."),
        ("Where is my data hosted?",
         "We host the products for you on secure servers, with encrypted nightly backups. "
         "If your company needs the software on its own server, ask us about a private installation."),
        ("How do I get a demo?",
         "Send us an enquiry using the form on any page. We'll reply within one working day to arrange "
         "a time, and we'll set the demo up around your business."),
    ),
    cta_title="Let's talk about your business",
    cta_text="Tell us what slows you down today. We'll show you how we would fix it, free and with no commitment.",
)

PRODUCTS = [
    dict(
        title="PetroDesk",
        slug="petrodesk",
        seo_title="PetroDesk | Petrochemical Trading & Blending Software (ERP)",
        search_description=(
            "PetroDesk is trading software for specialty petrochemicals: purchase, LCs, landed cost, blending, "
            "packing, lab results, dispatch documents, invoices and payments in one system."
        ),
        tagline="Trading, blending and finance software for specialty petrochemicals",
        summary=(
            "PetroDesk runs the whole trade in one place: supplier enquiries, purchase orders, letters of credit, "
            "blending and packing, lab results, dispatch, invoices and payments. Every document stays linked to "
            "its batch, and you see the margin before you confirm a deal."
        ),
        accent="amber",
        icon="drop",
        status="available",
        audience="For petrochemical traders, blenders and distributors",
        region="",
        highlights=bullets(
            "Landed cost per MT or KL, worked out automatically",
            "Live margin check before every sales order",
            "COA and MSDS bundled with every invoice at dispatch",
        ),
        problem_title="Spreadsheets can't keep up with a petrochemical trade",
        problem_text=(
            "<ul><li>Landed cost is worked out by hand, so the margin on a deal is a guess until it's too late.</li>"
            "<li>LC deadlines, advances and supplier balances live in someone's inbox.</li>"
            "<li>Finding the COA, bill of lading or bill of entry for one batch takes half an hour.</li>"
            "<li>Stock, quality and finance each keep their own numbers, and they never match.</li></ul>"
        ),
        features_title="Every step of the trade, in one system",
        features=feats(
            ("file", "Purchase and LCs",
             "Supplier enquiries, purchase orders in MT, KL or drums, advance payments and an LC document "
             "checklist with deadlines. Short deliveries are flagged on receipt."),
            ("chart", "Landed cost and live margin",
             "Product cost, freight, customs and handling add up to a landed cost per unit. Every quotation "
             "shows the gross profit before you confirm it."),
            ("wallet", "Sales and price lists",
             "Quotations, customer-specific price lists that apply themselves, sales orders, invoices, and "
             "credit and debit notes."),
            ("layers", "Trade document manager",
             "PO, proforma, commercial invoice, packing list, B/L, COO, COA, MSDS and bill of entry, all linked "
             "to the trade and batch. A completeness check flags what's missing."),
            ("flask", "Blending, packing and quality",
             "Batches, blends, packing runs and lab results, so every drum you ship traces back to what went into it."),
            ("truck", "Inventory and logistics",
             "Stock by batch and location, dispatch with delivery orders, and documents bundled automatically."),
            ("clock", "Advances, collections and ageing",
             "See how much of each advance is used, apply customer advances automatically, and chase overdue payments."),
            ("shield", "Approvals and roles",
             "Levels and designations decide who can do what. Key steps need a second person, so no one can "
             "order, receive and pay for the same goods alone."),
            ("lock", "Separated and backed up",
             "Each company's data is separated by row-level security in the database. Backups are encrypted "
             "nightly, kept offsite and restore-tested every week."),
        ),
        steps_title="From enquiry to cash, without re-typing",
        steps=steps(
            ("Buy", "Log the supplier enquiry, raise the PO, track the advance and the LC documents."),
            ("Receive and test", "Receive against the PO, flag shortages, record lab results by batch."),
            ("Sell with margin", "Quote from the customer's price list and see the margin before you confirm."),
            ("Dispatch and collect", "Dispatch with COA and MSDS attached, invoice, and track payment to the last rupee."),
        ),
        faqs=faqs(
            ("Who is PetroDesk for?",
             "Companies that trade, blend or pack specialty petrochemicals: base oils, bitumen, solvents, "
             "lubricants and similar products bought and sold by the MT, KL or drum."),
            ("Does PetroDesk handle letters of credit?",
             "Yes. Each purchase can carry an LC document checklist with deadlines, and PetroDesk tracks advances "
             "paid to suppliers against the purchase order."),
            ("How is landed cost calculated?",
             "PetroDesk adds the product cost, freight, customs and handling for each purchase and divides it by "
             "the quantity received, giving a landed cost per MT or KL that sales quotations use for the margin check."),
            ("Is our data safe?",
             "Each company's records are separated by PostgreSQL row-level security, so a missed filter in the code "
             "can't show one company's data to another. Backups are encrypted every night and restore-tested every week."),
            ("How is PetroDesk priced?",
             "Monthly or yearly plans, priced by how many people sign in. Every plan includes every feature. "
             "Ask us for a quote and a free trial."),
        ),
        pricing_text=(
            "<ul><li>Monthly or yearly plans, priced by the number of people who sign in</li>"
            "<li>Every plan includes every feature</li>"
            "<li>Free trial after a short demo</li></ul>"
        ),
        cta_title="See PetroDesk with your own trades",
        cta_text="Bring one real deal. We'll walk it through PetroDesk from enquiry to payment.",
        cta_button="Book a PetroDesk demo",
    ),
    dict(
        title="DealerDesk",
        slug="dealerdesk",
        seo_title="DealerDesk | EV & Vehicle Dealer Management Software for Nepal",
        search_description=(
            "DealerDesk is dealer management software for Nepal: vehicle sales, bookings, loans, exchanges, "
            "workshop jobs, spare parts and EV battery history, with BS dates and 13% VAT."
        ),
        tagline="EV-first dealer management software for Nepal",
        summary=(
            "DealerDesk runs a vehicle business from the first enquiry to after-sales: bookings, loans and "
            "exchanges, delivery, workshop jobs, spare parts and EV battery history, with Nepali (BS) dates "
            "and 13% VAT built in."
        ),
        accent="blue",
        icon="car",
        status="early_access",
        audience="For car and bike dealers, service centres and importers",
        region="Nepal",
        highlights=bullets(
            "Enquiry → booking → loan → delivery in one record",
            "Workshop job cards with high-voltage EV safety checks",
            "Bills with Nepali (BS) dates and 13% VAT",
        ),
        problem_title="A dealership runs on more than a billing app",
        problem_text=(
            "<ul><li>Enquiries sit in notebooks and phones, and follow-ups get forgotten.</li>"
            "<li>Bookings, loan files and exchange vehicles are tracked in separate places.</li>"
            "<li>The workshop can't see a vehicle's history or its battery health.</li>"
            "<li>Discounts get given without anyone approving them.</li></ul>"
        ),
        features_title="Sales, service and parts, in one place",
        features=feats(
            ("users", "Enquiries and follow-ups",
             "Log every walk-in and call with the model they want, and see who needs a follow-up today."),
            ("wallet", "Bookings, loans and exchanges",
             "Take a booking payment, add a loan or an exchange vehicle, collect the balance and deliver."),
            ("shield", "Discount approvals",
             "Discounts above your limit go to a manager for approval before the sale can go through."),
            ("wrench", "Workshop job cards",
             "Check in by number plate, note the complaints, estimate parts and labour, record the customer's "
             "approval and assign a technician."),
            ("bolt", "EV safety and battery history",
             "High-voltage work needs a certified technician and a completed isolation checklist. "
             "Battery history is kept and can't be changed."),
            ("box", "Parts counter",
             "Parts stock, price lists and every stock movement, linked to job cards and counter sales."),
            ("file", "Bills you can trust",
             "Bills show Nepali (BS) dates and 13% VAT. Invoice numbers have no gaps, and an invoice is "
             "cancelled with a credit note, never edited."),
            ("phone", "WhatsApp and SMS, ready to send",
             "Reminders and updates open in WhatsApp or SMS with the message already written. "
             "Staff press send, and DealerDesk records it."),
            ("globe", "Dealers and importers together",
             "An importer can see opted-in stock of its own vehicles at its dealers, with no prices, costs or customers."),
        ),
        steps_title="Every kind of vehicle business",
        steps=steps(
            ("New-vehicle dealers", "Sales, bookings, loans, delivery, service and parts for cars and bikes."),
            ("Used-vehicle resellers", "Buy, recondition and sell, with exchange vehicles from your own customers."),
            ("Service centres", "Job cards, estimates, technicians and a parts counter for any brand."),
            ("Importers", "Supply dealers, see network stock and handle submitted claims."),
        ),
        faqs=faqs(
            ("Is DealerDesk only for electric vehicles?",
             "No. DealerDesk is built EV-first, with high-voltage safety checks and battery history, but it handles "
             "petrol and diesel cars and bikes too."),
            ("Does DealerDesk use the Nepali calendar and VAT?",
             "Yes. Bills show Bikram Sambat (BS) dates and 13% VAT."),
            ("Is DealerDesk certified by the Inland Revenue Department?",
             "Not yet. DealerDesk is in early access, and IRD certification and the CBMS connection are needed "
             "before it can issue your real tax invoices. Join early access and we'll keep you updated on the timeline."),
            ("Can one business do only service, or only used vehicles?",
             "Yes. Each business chooses what it does in Settings, and the menu and home screen show only that."),
            ("Can staff send WhatsApp messages from DealerDesk?",
             "DealerDesk writes the message and opens WhatsApp or SMS on the phone the customer prefers. "
             "Staff press send, and DealerDesk records that it went."),
        ),
        pricing_text=(
            "<ul><li>Early-access pricing for the first dealers in Nepal</li>"
            "<li>Plans for single showrooms, multi-branch dealers and importers</li>"
            "<li>Setup and staff training included</li></ul>"
        ),
        cta_title="Join DealerDesk early access",
        cta_text="Tell us about your showroom or workshop. We'll set up a demo with your own models and price lists.",
        cta_button="Request early access",
    ),
    dict(
        title="CarbonLedger",
        slug="carbonledger",
        seo_title="CarbonLedger | Carbon Accounting & VSME Reporting Software for SMEs",
        search_description=(
            "CarbonLedger turns energy bills, fuel cards and accounting exports into a GHG Protocol inventory, "
            "a VSME report and filled-in customer sustainability questionnaires. Built for SMEs."
        ),
        tagline="Carbon accounting and VSME reporting for SMEs",
        summary=(
            "Measure once, answer every buyer, bank and tender request. CarbonLedger turns energy bills, fuel "
            "cards, accounting exports and invoices into a traceable GHG Protocol inventory, then writes your VSME "
            "report and fills in your customers' sustainability questionnaires in their own Excel files."
        ),
        accent="green",
        icon="leaf",
        status="pilot",
        audience="For SMEs without a sustainability team",
        region="Europe (DACH first)",
        highlights=bullets(
            "Reads PDFs, scans, photos, CSV and Excel exports",
            "Scope 1, 2 and 3, worked out to the GHG Protocol",
            "Fills in your buyer's own questionnaire file",
        ),
        problem_title="Every customer wants your carbon numbers, each in their own format",
        problem_text=(
            "<ul><li>Large customers, banks and tenders now ask suppliers for emissions data.</li>"
            "<li>Each one sends a different questionnaire, and someone has to fill it in by hand.</li>"
            "<li>Consultants are expensive, and their numbers are hard to trace back to the source bills.</li>"
            "<li>Small companies don't have a sustainability team to do any of it.</li></ul>"
        ),
        features_title="From bills to a signed-off inventory",
        features=feats(
            ("file", "Reads your documents",
             "Upload PDFs, scans, photos, CSV and Excel. German DATEV exports (SKR03/04) and fuel-card files "
             "are recognised, and duplicates and credit notes are handled."),
            ("check", "Review what matters",
             "Low-confidence lines come first, next to the source document. Only high-confidence lines can be "
             "confirmed in bulk."),
            ("chart", "GHG Protocol calculation",
             "Scope 1, Scope 2 (location- and market-based) and Scope 3, with spend-based estimates clearly labelled."),
            ("layers", "Versioned emission factors",
             "Factors from DESNZ, UBA and AIB, versioned so last year's numbers can always be reproduced."),
            ("lock", "Sign-off and lock",
             "Submit, approve and lock. Locking freezes the inventory, reports and answers. Reopening needs a "
             "reason, and the old version is kept."),
            ("sparkle", "Questionnaires answered for you",
             "Import a buyer's Excel or CSV and get answers from your inventory, each with its source. Units are "
             "checked, so a percentage question never gets an absolute figure."),
            ("globe", "VSME and ESRS reports",
             "The VSME basic module (B1–B11), an ESRS E1 export and read-only share links that trace any number "
             "back to its document."),
            ("users", "Industry profiles",
             "Manufacturing, logistics, food and general profiles adjust checklists and intensity metrics "
             "(per €m, per tonne, per tkm)."),
            ("shield", "Data protection by design",
             "External document reading only with a director's consent, full data export, and account deletion on request."),
        ),
        steps_title="Your first inventory in four steps",
        steps=steps(
            ("Set up", "A seven-step wizard covers your industry, company, boundary, reporting year and team."),
            ("Upload", "Drop in a year of energy bills, fuel-card exports, accounting exports and travel."),
            ("Review", "Confirm what CarbonLedger read, starting with anything it wasn't sure about."),
            ("Report", "Sign off, then download your VSME report and your customers' filled-in questionnaires."),
        ),
        faqs=faqs(
            ("What is the VSME standard?",
             "VSME is the voluntary sustainability reporting standard for small and medium-sized companies, "
             "published by EFRAG. Its basic module (B1–B11) covers the data that customers and banks most often "
             "ask suppliers for, including greenhouse-gas emissions."),
            ("Do I need sustainability expertise to use CarbonLedger?",
             "No. CarbonLedger is built for finance teams and managing directors. It asks plain-language "
             "questions, reads your documents, and shows its working for every number."),
            ("Is CarbonLedger an audit or certification?",
             "No. CarbonLedger prepares a traceable inventory and reports from your own data. If you need "
             "external assurance, an auditor can follow every number back to its source document."),
            ("Which languages does CarbonLedger support?",
             "English and German."),
            ("What does the pilot programme include?",
             "We're onboarding a small group of pilot companies. Pilots get hands-on help with setup and a direct "
             "line to the team building CarbonLedger."),
        ),
        pricing_text=(
            "<ul><li>Pilot pricing on request</li>"
            "<li>30-day trial for every new company</li>"
            "<li>Your data can be exported in full at any time</li></ul>"
        ),
        cta_title="Join the CarbonLedger pilot",
        cta_text="Send us one buyer questionnaire you've been asked to fill in. We'll show you how CarbonLedger answers it.",
        cta_button="Apply for the pilot",
    ),
]

SERVICE = dict(
    title="Custom Software Development",
    slug="custom-software-development",
    seo_title="Custom Software Development | Web Apps, ERP & Integrations",
    search_description=(
        "NepTech Systems builds custom business software: web applications, ERP and operations systems, "
        "customer portals, integrations and dashboards, using Python, Django, FastAPI and React."
    ),
    tagline="Software built around how your business works",
    summary=(
        "When off-the-shelf tools don't fit, we design and build software that does: internal systems, "
        "customer portals, integrations and reports. The same team and engineering standards behind PetroDesk, "
        "DealerDesk and CarbonLedger, applied to your problem."
    ),
    accent="violet",
    icon="code",
    highlights=bullets(
        "Fixed-scope phases, so you always know what you're paying for",
        "A working version to try every two weeks",
        "Tests, backups and documentation as standard",
    ),
    problem_title="When spreadsheets and generic software stop working",
    problem_text=(
        "<ul><li>Your process is what makes you different, and the software forces you to change it.</li>"
        "<li>Data is copied by hand between three or four systems.</li>"
        "<li>Reports take days to put together and are out of date when they're done.</li>"
        "<li>The last agency delivered something nobody could maintain.</li></ul>"
    ),
    features_title="What we build",
    features=feats(
        ("layers", "Business systems and ERP",
         "Operations, inventory, purchasing, sales and finance software, shaped around your own workflow and approvals."),
        ("globe", "Web apps and portals",
         "Customer and supplier portals, booking systems and internal tools that work on any device."),
        ("bolt", "Integrations and APIs",
         "Connect your accounting system, payment gateways, SMS, WhatsApp, banks and other software, so data moves on its own."),
        ("chart", "Dashboards and reporting",
         "Live dashboards and exports that answer the questions you ask every week."),
        ("sparkle", "AI document reading",
         "Pull data out of invoices, bills and forms automatically, with a person reviewing anything uncertain."),
        ("box", "Data migration",
         "Move years of spreadsheets and old-system records into the new system, checked and reconciled."),
        ("shield", "Security built in",
         "Role-based access, audit trails, data separation, encrypted backups and HTTPS from day one."),
        ("wrench", "Support and maintenance",
         "Monitoring, updates, fixes and new features after launch, on a plan that suits you."),
        ("cloud", "Hosting and DevOps",
         "Docker-based deployments on cloud or your own servers, with automated backups and restore tests."),
    ),
    steps_title="How a project runs",
    steps=steps(
        ("Discover", "We learn how your business works today and agree what success looks like, in writing."),
        ("Design", "Screens, data and workflows on paper first, so changes are cheap and nothing is a surprise."),
        ("Build in sprints", "A working version every two weeks. You test it with real data and steer what comes next."),
        ("Launch and support", "Data migration, training, go-live and ongoing support from the people who built it."),
    ),
    technologies="Python, Django, FastAPI, Wagtail, React, TypeScript, PostgreSQL, Tailwind CSS, Docker, REST APIs",
    faqs=faqs(
        ("How much does custom software cost?",
         "It depends on scope. After a free discovery call we send a written estimate broken into phases, so "
         "you can start small and decide on the next phase once you've seen the first one working."),
        ("How long does a project take?",
         "A focused internal tool can be live in four to eight weeks. Larger systems are delivered in phases, "
         "with something usable early on."),
        ("Who owns the code?",
         "Ownership is set out in the contract before work starts. Most clients take full ownership of the code "
         "and data once the project is paid for."),
        ("Do you support the software after launch?",
         "Yes. We offer support plans covering monitoring, fixes, updates and new features."),
        ("Can you take over an existing system?",
         "Often, yes. We start with a short code and infrastructure review and tell you honestly whether to "
         "improve it or replace it."),
    ),
    cta_title="Tell us what you need built",
    cta_text="Describe the problem in a few lines. We'll reply with questions, a rough approach and next steps.",
    cta_button="Discuss your project",
)

ABOUT = dict(
    title="About us",
    slug="about",
    seo_title="About NepTech Systems | Business Software Company",
    search_description=(
        "NepTech Systems builds industry software products and custom business software. Learn what we "
        "build, how we work and what we believe."
    ),
    intro=(
        "NepTech Systems is a software company. We build focused products for industries that generic "
        "software serves badly, and custom software for businesses that need their own."
    ),
    body=body(
        ("h", "What we do"),
        ("p", "<p>Most business software is built for everyone, so it fits no one particularly well. A petrochemical "
              "trader needs landed cost per MT and LC deadlines. A vehicle dealer needs BS dates, loan files and "
              "battery history. A manufacturer answering a customer's carbon questionnaire needs Scope 2 "
              "market-based factors. Generic tools leave all of that to spreadsheets.</p>"
              "<p>We build software that starts from those details. Today that means three products: "
              "<b>PetroDesk</b>, <b>DealerDesk</b> and <b>CarbonLedger</b>. We also offer a custom development "
              "service for companies whose needs are their own.</p>"),
        ("h", "How we work"),
        ("p", "<ul><li><b>Start from the real process.</b> We learn how your team works before we design a screen.</li>"
              "<li><b>Build in the controls.</b> Approvals, audit trails and data separation are built in from day one, "
              "not added later.</li>"
              "<li><b>Show, don't promise.</b> You see working software early and often.</li>"
              "<li><b>Say what isn't done.</b> If a feature isn't ready, we tell you.</li></ul>"),
        ("h", "Our products"),
        ("p", "<p><a href=\"/products/petrodesk/\">PetroDesk</a> covers trading, blending and finance for specialty petrochemicals. "
              "<a href=\"/products/dealerdesk/\">DealerDesk</a> is EV-first dealer management for Nepal. "
              "<a href=\"/products/carbonledger/\">CarbonLedger</a> handles carbon accounting and VSME reporting for SMEs.</p>"),
    ),
)

PRIVACY = dict(
    title="Privacy policy",
    slug="privacy-policy",
    seo_title="Privacy Policy | NepTech Systems",
    search_description="How NepTech Systems collects, uses and protects personal data on neptechsystems.com.",
    intro="This policy explains what personal data we collect on neptechsystems.com, why, and what your rights are.",
    body=body(
        ("h", "Who we are"),
        ("p", "<p>NepTech Systems (“we”, “us”) runs neptechsystems.com. For any privacy question, email "
              "<a href=\"mailto:info@neptechsystems.com\">info@neptechsystems.com</a>.</p>"),
        ("h", "What we collect"),
        ("p", "<ul><li><b>Enquiries.</b> When you send the contact form we receive your name, email, and any phone "
              "number, company, country and message you choose to give.</li>"
              "<li><b>Technical data.</b> Our server records your IP address with each enquiry to prevent spam, "
              "and keeps standard server logs.</li>"
              "<li><b>Analytics.</b> If analytics is switched on, we use Google Analytics to count visits and "
              "see which pages are useful. It does not tell us who you are.</li></ul>"),
        ("h", "How we use it"),
        ("p", "<p>We use your enquiry only to reply to you and to discuss the product or service you asked about. "
              "We do not sell your data or add you to marketing lists without asking.</p>"),
        ("h", "Cookies"),
        ("p", "<p>The website sets only the cookies it needs to work, including a security cookie that protects "
              "the contact form. Analytics cookies are set only when analytics is enabled.</p>"),
        ("h", "How long we keep it"),
        ("p", "<p>We keep enquiries for as long as we are in contact with you, and for up to two years afterwards "
              "unless you ask us to delete them sooner.</p>"),
        ("h", "Your rights"),
        ("p", "<p>You can ask to see, correct or delete the personal data we hold about you. Email "
              "<a href=\"mailto:info@neptechsystems.com\">info@neptechsystems.com</a> and we will reply within 30 days.</p>"),
        ("h", "Our products"),
        ("p", "<p>PetroDesk, DealerDesk and CarbonLedger have their own terms and data-processing agreements, "
              "which customers receive before signing up.</p>"),
    ),
)

TERMS = dict(
    title="Terms of use",
    slug="terms",
    seo_title="Terms of Use | NepTech Systems",
    search_description="The terms that apply when you use the neptechsystems.com website.",
    intro="These terms cover your use of the neptechsystems.com website. Our products have their own subscription terms.",
    body=body(
        ("h", "Using this website"),
        ("p", "<p>You may browse and share the content of this website for personal and business information. "
              "Please don't copy it wholesale, misuse the contact form, or try to break the site.</p>"),
        ("h", "Information on the site"),
        ("p", "<p>We work to keep product descriptions accurate, but features, availability and prices can change. "
              "What we agree with you in writing is what counts.</p>"),
        ("h", "Trademarks"),
        ("p", "<p>NepTech Systems, PetroDesk, DealerDesk and CarbonLedger, and their logos, belong to NepTech Systems.</p>"),
        ("h", "Links to other sites"),
        ("p", "<p>We are not responsible for the content of websites we link to.</p>"),
        ("h", "Liability"),
        ("p", "<p>This website is provided as it is. To the extent the law allows, we are not liable for losses "
              "that come from using it.</p>"),
        ("h", "Contact"),
        ("p", "<p>Questions about these terms: <a href=\"mailto:info@neptechsystems.com\">info@neptechsystems.com</a>.</p>"),
    ),
)

POSTS = [
    dict(
        title="Landed cost in petrochemical trading: what it is and why it decides your margin",
        slug="landed-cost-petrochemical-trading",
        date=datetime.date(2026, 12, 1),
        topic="Petrochemicals",
        seo_title="Landed Cost in Petrochemical Trading: How to Calculate It",
        search_description=(
            "How to calculate landed cost per MT or KL for petrochemical imports (product, freight, customs and "
            "handling) and why it should be known before you quote."
        ),
        summary=(
            "Your margin on a petrochemical trade isn't the gap between the purchase and selling price. It's the "
            "gap between the landed cost and the selling price. Here is how to work it out, and why it should be "
            "known before you quote."
        ),
        body=body(
            ("p", "<p>Ask a trader what they made on a deal and you'll often hear the difference between the supplier's "
                  "price and the customer's. That number leaves out everything that happened in between: freight, insurance, "
                  "customs duty, port and handling charges, and any quantity lost along the way.</p>"),
            ("h", "What goes into landed cost"),
            ("p", "<ul><li><b>Product cost</b>, at the rate on the purchase order and converted at the rate you actually paid.</li>"
                  "<li><b>Freight and insurance</b> to your port or warehouse.</li>"
                  "<li><b>Customs duty and taxes</b> that you can't recover.</li>"
                  "<li><b>Handling</b>: port charges, clearing agent, transport, drumming or packing.</li></ul>"
                  "<p>Add them up and divide by the quantity <i>received</i>, not the quantity ordered. "
                  "That gives the landed cost per MT or KL.</p>"),
            ("h", "Why the quantity received matters"),
            ("p", "<p>If you ordered 100 MT and received 98.5 MT, the cost of the missing 1.5 MT is spread over what "
                  "arrived. Use the ordered quantity and you overstate your margin on every tonne you sell.</p>"),
            ("h", "Know it before you quote"),
            ("p", "<p>Most traders work out landed cost after the fact, in a spreadsheet, once all the bills are in. "
                  "By then the stock has been sold. Margin is only useful while it can still change the price.</p>"),
            ("cta", "See landed cost and live margin in PetroDesk",
             "PetroDesk works out landed cost per unit from your purchase, freight, customs and handling, and shows "
             "the margin on every quotation.", "Book a demo", "/contact/?interest=petrodesk"),
        ),
    ),
    dict(
        title="Choosing dealer management software in Nepal: a practical checklist",
        slug="dealer-management-software-nepal-checklist",
        date=datetime.date(2026, 12, 5),
        topic="Dealers",
        seo_title="Dealer Management Software in Nepal: A Buyer's Checklist",
        search_description=(
            "What vehicle dealers in Nepal should check before choosing dealer management software: BS dates, "
            "13% VAT, loans and exchanges, workshop, parts and EV battery history."
        ),
        summary=(
            "Car and bike dealers in Nepal are moving from billing software and notebooks to full dealer management "
            "systems. Here's what to check before you choose one, especially if you sell EVs."
        ),
        body=body(
            ("p", "<p>A dealership is several businesses under one roof: sales, finance, workshop and parts. "
                  "Software that only prints a bill leaves most of the work on paper. Use this checklist when you "
                  "compare options.</p>"),
            ("h", "1. Local dates and tax"),
            ("p", "<p>Bills and reports should show Bikram Sambat dates and apply 13% VAT correctly. Ask whether the "
                  "vendor is working towards IRD certification, and when it is expected.</p>"),
            ("h", "2. The whole sale, not just the invoice"),
            ("p", "<p>Look for enquiries and follow-ups, booking payments, loan files, exchange vehicles and delivery "
                  "in one record, so nothing gets lost between steps.</p>"),
            ("h", "3. Controls on discounts and invoices"),
            ("p", "<p>Discounts above a limit should need a manager's approval. Invoices should be cancelled with a "
                  "credit note, never edited, and numbered without gaps.</p>"),
            ("h", "4. A workshop that knows the vehicle"),
            ("p", "<p>Job cards should start from the number plate and show the vehicle's history, with estimates the "
                  "customer approves before work starts.</p>"),
            ("h", "5. EV-specific safety"),
            ("p", "<p>If you sell or service EVs, check that high-voltage work can be limited to certified technicians, "
                  "with an isolation checklist, and that battery history is kept and can't be changed.</p>"),
            ("h", "6. Only what your business does"),
            ("p", "<p>A service centre doesn't need a sales menu. Good software lets each business switch on only the "
                  "parts it uses.</p>"),
            ("cta", "DealerDesk was built around this checklist",
             "Early access is open for dealers in Nepal.", "Request early access", "/contact/?interest=dealerdesk"),
        ),
    ),
    dict(
        title="Your customer sent a sustainability questionnaire. Now what?",
        slug="supplier-sustainability-questionnaire-vsme",
        date=datetime.date(2026, 12, 10),
        topic="Sustainability",
        seo_title="How SMEs Can Answer Customer Sustainability Questionnaires (VSME)",
        search_description=(
            "A practical guide for SMEs asked by customers for carbon and sustainability data: what's usually asked, "
            "where the data comes from, and how the VSME standard helps."
        ),
        summary=(
            "More and more small suppliers are getting carbon questionnaires from their customers, banks and tenders. "
            "Here's what they usually ask, where the answers come from, and how to answer them once instead of every time."
        ),
        body=body(
            ("p", "<p>Large companies have to report the emissions in their supply chain, so they ask their suppliers. "
                  "For a small company without a sustainability team, the first questionnaire can feel overwhelming. "
                  "Most of the answers are already in your bills.</p>"),
            ("h", "What customers usually ask"),
            ("p", "<ul><li>Your Scope 1 emissions: fuel you burn in your own boilers, vehicles and machines.</li>"
                  "<li>Your Scope 2 emissions: electricity and heat you buy.</li>"
                  "<li>Sometimes parts of Scope 3, such as business travel, purchased goods or transport.</li>"
                  "<li>Intensity figures, such as emissions per million in revenue or per tonne produced.</li>"
                  "<li>Policies and targets: whether you have them, and what they say.</li></ul>"),
            ("h", "Where the data comes from"),
            ("p", "<p>Energy bills, fuel-card statements and your accounting export cover most of Scope 1 and 2. "
                  "Each line is multiplied by a published emission factor. The work is in collecting the documents, "
                  "reading them correctly and keeping a trail from each number back to its source.</p>"),
            ("h", "Answer once with VSME"),
            ("p", "<p>The VSME standard from EFRAG gives SMEs one structure for this data. Its basic module covers what "
                  "most customers and banks ask for. Prepare it once a year and most questionnaires become a copy "
                  "exercise rather than a research project.</p>"),
            ("cta", "Let CarbonLedger fill in the questionnaire",
             "Upload your bills, review the results, and download your customer's own Excel file with the answers "
             "filled in.", "Join the pilot", "/contact/?interest=carbonledger"),
        ),
    ),
]


class Command(BaseCommand):
    help = "Create the site's pages with starter content (existing pages are left alone)."

    def _child(self, parent, model, data):
        existing = model.objects.child_of(parent).filter(slug=data["slug"]).first()
        if existing:
            return existing, False
        page = model(**data)
        parent.add_child(instance=page)
        page.save_revision().publish()
        return page, True

    def handle(self, *args, **opts):
        root = Page.get_first_root_node()
        home = HomePage.objects.first()
        created = []
        if not home:
            # Remove Wagtail's default "Welcome" page, then add ours.
            for p in root.get_children().filter(slug="home"):
                if not isinstance(p.specific, HomePage):
                    p.delete()
            home = HomePage(**HOME)
            root.add_child(instance=home)
            home.save_revision().publish()
            created.append(home.title)

        site = Site.objects.filter(is_default_site=True).first()
        if site:
            site.root_page = home
            site.site_name = "NepTech Systems"
            site.save()
        else:
            site = Site.objects.create(hostname="localhost", port=80, root_page=home, is_default_site=True,
                                       site_name="NepTech Systems")
        SiteSettings.for_site(site)

        products_index, new = self._child(home, ProductIndexPage, dict(
            title="Products", slug="products",
            seo_title="Business Software Products | PetroDesk, DealerDesk, CarbonLedger",
            search_description="Industry software from NepTech Systems: PetroDesk for petrochemical traders, "
                               "DealerDesk for vehicle dealers and CarbonLedger for SME carbon reporting.",
            intro="Three products, each built around the documents, rules and approvals of one industry.",
        ))
        new and created.append("Products")
        for data in PRODUCTS:
            page, new = self._child(products_index, ProductPage, data)
            new and created.append(page.title)

        services_index, new = self._child(home, ServiceIndexPage, dict(
            title="Services", slug="services",
            seo_title="Software Development Services | NepTech Systems",
            search_description="Custom software development from NepTech Systems: business systems, web apps, "
                               "integrations and dashboards.",
            intro="When no product fits, we build the software you need.",
        ))
        new and created.append("Services")
        page, new = self._child(services_index, ServicePage, SERVICE)
        new and created.append(page.title)

        for data in (ABOUT, PRIVACY, TERMS):
            page, new = self._child(home, StandardPage, data)
            new and created.append(page.title)

        blog, new = self._child(home, BlogIndexPage, dict(
            title="Blog", slug="blog",
            seo_title="Blog | Guides on Petrochemical Trading, Dealerships and Carbon Reporting",
            search_description="Practical guides from NepTech Systems on petrochemical trading, vehicle dealerships, "
                               "carbon accounting and business software.",
            intro="Practical guides for people who run trading companies, dealerships and growing businesses.",
        ))
        new and created.append("Blog")
        for data in POSTS:
            page, new = self._child(blog, BlogPostPage, data)
            new and created.append(page.title)

        contact, new = self._child(home, ContactPage, dict(
            title="Contact us", slug="contact",
            seo_title="Contact NepTech Systems | Book a Demo or Discuss a Project",
            search_description="Book a free demo of PetroDesk, DealerDesk or CarbonLedger, or tell us about your "
                               "custom software project. We reply within one working day.",
            intro="Book a demo, ask about pricing, or tell us about a project. We reply to every message within one working day.",
        ))
        new and created.append("Contact")

        # Menu order: products, services, about, blog, contact
        for p in (products_index, services_index, blog, contact):
            if not p.show_in_menus:
                p.show_in_menus = True
                p.save_revision().publish()

        self.stdout.write(f"Created {len(created)} page(s)" + (": " + ", ".join(created) if created else ""))
