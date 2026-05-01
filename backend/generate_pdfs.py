from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

out = "/home/claude/cinewise/backend/app/data/pdf"

styles = getSampleStyleSheet()
h1 = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=18, spaceAfter=12)
h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=13, spaceAfter=8)
body = styles["BodyText"]

def make_pdf(filename, title, sections):
    doc = SimpleDocTemplate(f"{out}/{filename}", pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    story = [Paragraph(title, h1), Spacer(1, 12)]
    for heading, paras in sections:
        story.append(Paragraph(heading, h2))
        for p in paras:
            story.append(Paragraph(p, body))
            story.append(Spacer(1, 6))
    doc.build(story)
    print(f"Generated {filename}")

# 1. Quarterly Executive Report
make_pdf("quarterly_executive_report.pdf", "CineWise Entertainment — Q1 2025 Executive Report", [
    ("Executive Summary", [
        "Q1 2025 demonstrated strong performance across our Sci-Fi and Drama verticals, with total platform views increasing 28% YoY. Premium subscriptions grew 17% driven by the successful launch of Stellar Run.",
        "Comedy titles continue to underperform, with average ratings 1.2 points below platform mean. Leadership has flagged this genre for content strategy review in Q2.",
        "Marketing ROI improved significantly for Social and Influencer channels, while traditional TV spend showed declining efficiency.",
    ]),
    ("Top Performers", [
        "Stellar Run (Sci-Fi, 2025) emerged as the breakout title of the quarter, generating 340% more views in its first 60 days compared to previous Sci-Fi launches. Social media virality, particularly short-form clips, drove 65% of new viewer acquisition.",
        "Dark Orbit maintained strong retention from 2024 with a 78% completion rate — the highest on the platform. Drama titles Quiet Hours and Echo Chamber showed steady audience growth week-over-week.",
    ]),
    ("Genre Analysis", [
        "Sci-Fi: Leading genre by engagement. Average completion rate 74%. Viewer demographic skews 25-34 male.",
        "Drama: Second strongest. High retention among 35-44 female viewers. Consistent performance across all cities.",
        "Action: Solid performance in Tier-1 cities. Neon Pulse performed particularly well on mobile devices.",
        "Comedy: Significant underperformance. Comedy Gold and Laugh Track both received below-average ratings. Viewer drop-off at the 20-minute mark is 3x higher than other genres. Root cause analysis suggests script quality and casting mismatches with audience expectations.",
        "Horror: Niche but loyal audience. The Hollow generated strong word-of-mouth in 18-24 age group.",
    ]),
    ("Regional Highlights", [
        "Mumbai remained the highest-engagement city across all metrics — views, completion rates, and revenue. Delhi showed the fastest growth rate at 34% MoM.",
        "Southern cities (Bangalore, Chennai, Hyderabad) showed strong Drama consumption. Action titles performed best in Delhi and Pune.",
    ]),
    ("Strategic Recommendations", [
        "1. Accelerate Sci-Fi pipeline — greenlight 2 additional productions for 2025 release.",
        "2. Comedy genre requires urgent content strategy review. Consider bringing in external creative consultants.",
        "3. Increase Influencer channel budget by 25% given demonstrated ROI improvement.",
        "4. Invest in Mumbai and Delhi marketing, focusing on Premium subscription conversion.",
        "5. Explore regional language content for southern cities to boost Drama engagement further.",
    ]),
])

# 2. Campaign Performance Summary
make_pdf("campaign_performance_summary.pdf", "CineWise — Campaign Performance Summary H1 2025", [
    ("Overview", [
        "This report summarizes marketing campaign performance across all active channels for the first half of 2025. Total marketing spend was INR 48 crore across Social, TV, OOH, Search, and Influencer channels.",
        "Overall campaign efficiency improved 22% compared to H1 2024, driven primarily by improved targeting algorithms on Social and the growing effectiveness of Influencer partnerships.",
    ]),
    ("Channel Performance", [
        "Social Media: Highest ROI channel. CPM reduced 18% YoY. Stellar Run's campaign achieved viral coefficient of 2.3, well above the 1.0 breakeven threshold. Short-form video content (15-30 seconds) outperformed all other formats.",
        "Influencer: Second-best ROI. Micro-influencers (100K-500K followers) delivered 3x better conversion than mega-influencers. Regional influencer partnerships in Tamil Nadu and Karnataka showed promising early results.",
        "Search: Consistent performer. Intent-based targeting effective for Drama and Sci-Fi genres. Comedy titles showed poor Search performance, correlating with lower organic interest.",
        "TV: Declining efficiency. CPM increased 12% while conversion rates dropped. Recommend reducing TV allocation by 30% in H2.",
        "OOH (Out-of-Home): Limited measurability. Mumbai metro placements correlated with 8% lift in app downloads during campaign windows.",
    ]),
    ("Stellar Run Campaign Analysis", [
        "The Stellar Run launch campaign is the most successful in company history. The 'Run the Stars' campaign concept resonated strongly with the 18-34 demographic.",
        "Key factors: (1) Teaser strategy 6 weeks before launch built anticipation. (2) Influencer unboxing events generated earned media valued at 4x paid spend. (3) In-app countdown feature drove daily active user spikes of 180% on launch day.",
        "Total campaign cost: INR 8.2 crore. Estimated viewer LTV generated: INR 34 crore. ROAS: 4.15x.",
    ]),
    ("Comedy Campaign Findings", [
        "Comedy titles received proportionally equal marketing spend but achieved significantly lower conversion and retention metrics. Comedy Gold's campaign generated strong awareness (top 3 in recall surveys) but failed to convert to views.",
        "Hypothesis: The marketing successfully reached audiences, but the content failed to meet expectations set by marketing materials. This is a content-market fit issue, not a marketing execution failure.",
    ]),
])

# 3. Audience Behavior Report
make_pdf("audience_behavior_report.pdf", "CineWise — Audience Behavior & Engagement Report 2025", [
    ("Methodology", [
        "This report is based on anonymized behavioral data from 5,000+ active viewers across the CineWise platform. Data covers watch activity, completion rates, device preferences, and session patterns from January to June 2025.",
    ]),
    ("Viewing Patterns", [
        "Peak viewing hours are 8-11 PM IST across all demographics. Weekend viewing is 2.3x weekday viewing. Mobile is the dominant device (52%), followed by TV (28%), Desktop (14%), and Tablet (6%).",
        "Average session length is 94 minutes — indicating multi-episode or double-feature behavior. Viewers who complete a title have a 67% probability of watching another title within the same session.",
    ]),
    ("Demographic Insights", [
        "18-24 (GenZ): Highest engagement on Horror and Sci-Fi. Strongly mobile-first. Heavy social sharing behavior. Short attention span — 40% drop-off within first 10 minutes if not hooked.",
        "25-34 (Millennials): Largest subscriber segment. Broad genre taste. High Premium tier conversion. Most likely to use multiple devices.",
        "35-44: Drama-dominant. High completion rates. Less sensitive to marketing — relies on word of mouth and ratings.",
        "45-54 and 55+: Smaller but high-value segments. Prefer longer, slower-paced content. High TV device usage.",
    ]),
    ("Stellar Run — Why It Is Trending", [
        "Stellar Run exhibits a rare 'compound growth' pattern. Unlike typical new releases that peak at launch and decline, Stellar Run's viewership has grown 23% in weeks 5-8 post-launch compared to weeks 1-4.",
        "Driver analysis: (1) Word-of-mouth referral rate of 34% — viewers actively recommending to peers. (2) Strong social clip virality — the 'Zero Gravity' scene (minute 47) has been shared 2.1M times across platforms. (3) Review score has improved over time as initial casual viewers are replaced by core Sci-Fi enthusiasts with higher appreciation.",
        "Stellar Run is now the #1 'binge catalyst' — viewers who watch it have the highest probability of subscribing to Premium within 7 days.",
    ]),
    ("Genre Engagement Depth", [
        "Sci-Fi: Highest average watch percentage (76%). Viewers tend to rewatch within 30 days.",
        "Drama: Second highest (71%). Strongest emotional resonance scores.",
        "Action: High initial viewership but lower completion (58%). Appeal is broad but shallow.",
        "Comedy: Critically low completion rate (41%). Significant negative sentiment in reviews. Primary complaint: 'Not as funny as expected'.",
        "Romance: Growing niche with strong 25-34 female engagement. Night Bloom and Tender Hearts driving this vertical.",
    ]),
])

# 4. Content Roadmap
make_pdf("content_roadmap.pdf", "CineWise — Content Roadmap Q3-Q4 2025", [
    ("Strategic Direction", [
        "Based on Q1-Q2 performance data and audience behavior analysis, the content strategy for H2 2025 prioritizes Sci-Fi expansion, Drama quality investment, and Comedy genre reformation.",
        "Total content budget for H2: INR 180 crore. Allocation: Sci-Fi 35%, Drama 30%, Action 20%, Romance 10%, Comedy 5%.",
    ]),
    ("Confirmed Productions", [
        "Stellar Run 2 (Sci-Fi, Q4 2025): Sequel greenlit given exceptional S1 performance. Same director. Expanded universe storyline.",
        "The Inheritance (Drama, Q3 2025): Multi-generational family saga. Targeting 35-44 female demographic. Pan-India regional rollout.",
        "Storm Protocol (Action, Q3 2025): High-octane thriller. Targeting 18-34 male demographic in metro cities.",
        "Second Chance (Romance, Q4 2025): Holiday release. Night Bloom director returning.",
    ]),
    ("Comedy Reformation Plan", [
        "Comedy is being restructured. New creative head appointed in May 2025. Focus shifting from slapstick to character-driven situational comedy.",
        "Two comedy pilots in development with external writers. Audience testing panels established in Mumbai and Bangalore.",
        "Target: Raise Comedy genre average rating from 2.2 to 3.5 by Q4 2026.",
    ]),
    ("Regional Language Expansion", [
        "Tamil and Telugu content slate announced: 4 titles in pre-production. Expected to drive 25% growth in southern city engagement.",
        "Hindi dubbing quality initiative launched to improve regional title accessibility.",
    ]),
])

# 5. Policy Guidelines
make_pdf("policy_guidelines.pdf", "CineWise — Internal Data & AI Usage Policy Guidelines", [
    ("Data Classification", [
        "Level 1 (Public): Marketing materials, released title information, general platform statistics.",
        "Level 2 (Internal): Aggregated viewer statistics, genre performance, regional metrics. Shareable within company.",
        "Level 3 (Confidential): Individual viewer data, PII, financial projections, unreleased content details. Restricted access.",
        "Level 4 (Restricted): Contract terms, acquisition prices, board materials. Executive access only.",
    ]),
    ("AI Assistant Usage Rules", [
        "The CineWise AI Analytics Assistant may access Level 1 and Level 2 data only.",
        "Individual viewer PII must never be surfaced in AI responses. All queries must return aggregated results with minimum group size of 50 viewers.",
        "AI-generated insights must be clearly labeled as AI-generated and must cite data sources.",
        "Users must not attempt to extract raw data through prompt injection or indirect queries.",
    ]),
    ("Access Control", [
        "Authentication is required for all AI assistant queries. Role-based access controls are enforced at the API layer.",
        "All queries are logged with user identity, timestamp, and tool calls made.",
        "Anomalous query patterns trigger automated security review.",
    ]),
    ("Data Retention", [
        "Viewer activity data retained for 24 months. Anonymized aggregate data retained indefinitely.",
        "Query logs retained for 12 months for audit purposes.",
        "AI conversation history is not stored beyond the active session.",
    ]),
])

print("All PDFs generated.")
