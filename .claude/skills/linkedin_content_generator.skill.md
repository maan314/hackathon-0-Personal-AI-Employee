# LinkedIn Content Generator Skill

**Skill Type:** Silver Tier - Content Creation & Marketing
**Purpose:** Generate high-quality LinkedIn posts aligned with business goals

---

## Trigger

When user requests LinkedIn content generation or on scheduled basis (e.g., weekly)

---

## Workflow

### Step 1: Read Business Goals

Read `AI_Employee_Vault/Business_Goals.md` to understand:
- Current business objectives
- Target audience
- Key value propositions
- Focus areas for the period
- Recent wins or milestones
- Pain points we solve

**Extract Key Information:**
```python
def read_business_goals():
    """
    Read and parse Business_Goals.md

    Returns:
        dict: Parsed business goals
    """
    with open('AI_Employee_Vault/Business_Goals.md', 'r') as f:
        content = f.read()

    return {
        'weekly_focus': extract_weekly_focus(content),
        'target_audience': extract_target_audience(content),
        'value_props': extract_value_propositions(content),
        'recent_wins': extract_recent_wins(content),
        'pain_points': extract_pain_points(content)
    }
```

### Step 2: Identify Weekly Focus Area

Determine the primary topic for this week's content:

**Focus Area Categories:**
1. **Cost Reduction** - How AI automation saves money
2. **Time Savings** - Efficiency and productivity gains
3. **Scaling** - Growing without proportional cost increase
4. **Quality** - Consistency and error reduction
5. **Innovation** - Staying competitive with AI
6. **Case Studies** - Real results and success stories
7. **Industry Trends** - What's happening in AI automation
8. **Founder Insights** - Lessons learned, challenges overcome

**Selection Criteria:**
- Aligns with current business goals
- Relevant to target audience
- Timely and topical
- Not recently covered
- High engagement potential

### Step 3: Generate Post Components

Create each element of the LinkedIn post:

#### A. Hook (First 1-2 Lines)

**Purpose:** Stop the scroll, grab attention

**Techniques:**
- Bold statement or statistic
- Provocative question
- Contrarian viewpoint
- Personal story opening
- Surprising fact

**Examples:**
- "We cut operational costs by 40% in 90 days. Here's how:"
- "Most founders waste 30 hours/week on tasks AI could handle."
- "The AI automation playbook nobody talks about:"
- "I spent $50K learning this the hard way. You don't have to."

**Formula:**
```
[Specific Result/Number] + [Timeframe] + [Promise/Intrigue]
```

#### B. Insight Paragraph (3-5 Sentences)

**Purpose:** Establish authority, provide context

**Structure:**
1. Expand on the hook
2. Share the "why" behind the insight
3. Connect to reader's situation
4. Set up the value points

**Tone:**
- Authoritative but relatable
- Founder-to-founder
- Based on real experience
- No fluff or jargon

**Example:**
```
As a founder, every dollar and every hour counts. But most startups
burn resources on repetitive tasks that AI could handle in minutes.

The problem isn't technology - it's knowing where to start. After
implementing AI automation for 50+ companies, I've seen the same
pattern: start small, prove value, then scale.
```

#### C. Value Bullet Points (3-5 Points)

**Purpose:** Deliver actionable insights

**Format:**
```
✅ Point 1: [Specific action or insight]
✅ Point 2: [Specific action or insight]
✅ Point 3: [Specific action or insight]
```

**Guidelines:**
- Each point is actionable
- Specific, not generic
- Results-oriented
- Easy to scan
- Use emojis sparingly (✅ ⚡ 💡 🎯)

**Example:**
```
✅ Customer support: AI handles 70% of inquiries automatically
✅ Data processing: 10 hours → 30 minutes with automation
✅ Email triage: Zero manual sorting, instant prioritization
✅ Reporting: Real-time dashboards, no manual updates
```

#### D. Call-to-Action (1-2 Lines)

**Purpose:** Drive engagement and conversation

**Types:**

**Engagement CTA:**
- "What's one task eating up your time? Let's discuss 👇"
- "Which of these would have the biggest impact for you?"
- "Drop a comment if you want the full playbook."

**Value CTA:**
- "DM me 'AUTOMATE' for the complete framework."
- "Comment 'GUIDE' and I'll send you the checklist."
- "Want help implementing this? Let's talk."

**Soft CTA (Preferred):**
- Question that invites discussion
- No hard ask
- Builds relationship first
- Encourages comments

#### E. Hashtags (3-5 Tags)

**Purpose:** Increase reach and discoverability

**Strategy:**
- Mix of broad and niche tags
- Industry-relevant
- Not overused
- Professional tone

**Core Tags:**
- #AIAutomation
- #Startups
- #Entrepreneurship
- #BusinessEfficiency
- #FounderLife

**Topic-Specific Tags:**
- Cost reduction: #CostReduction #LeanStartup
- Scaling: #ScaleUp #GrowthHacking
- Productivity: #Productivity #TimeManagement
- Innovation: #Innovation #FutureOfWork

**Format:**
```
#Tag1 #Tag2 #Tag3 #Tag4 #Tag5
```

### Step 4: Assemble Complete Post

**Post Structure:**

```markdown
[Hook - 1-2 lines]

[Insight paragraph - 3-5 sentences]

[Value bullet points - 3-5 points]

[Call-to-action - 1-2 lines]

[Hashtags - 3-5 tags]
```

**Character Limit:** Keep under 1,500 characters for optimal engagement (LinkedIn allows 3,000)

**Formatting:**
- Short paragraphs (1-3 sentences)
- Line breaks for readability
- Emojis used sparingly
- Bold text for emphasis (use **text**)

### Step 5: Create Content Plan

Create file: `Plans/Plan_linkedin_content_<timestamp>.md`

**Template:**

```markdown
---
type: linkedin_content_plan
status: pending
created_at: <ISO 8601 timestamp>
weekly_focus: <Focus area>
requires_approval: true
---

# LinkedIn Content Plan: <Topic>

## Weekly Focus

**Topic:** <Focus area>
**Objective:** <What we want to achieve>
**Target Audience:** <Who this is for>

## Business Goals Alignment

**Current Goal:** <From Business_Goals.md>
**How This Supports:** <Explanation>

## Post Draft

---

<Hook>

<Insight paragraph>

<Value bullet points>

<Call-to-action>

<Hashtags>

---

## Post Analysis

**Character Count:** <count> / 3,000
**Tone:** Authoritative, Founder-level, Professional
**Engagement Hooks:** <List hooks used>
**Expected Outcome:** <What we hope to achieve>

## Approval Required

**YES**

All LinkedIn posts require approval before publishing.

## Publishing Schedule

**Recommended Time:** Tuesday or Thursday, 8-10 AM
**Reason:** Maximum engagement during business hours

## Notes

<Any additional context or considerations>
```

---

## Content Examples

### Example 1: Cost Reduction Focus

```markdown
---
type: linkedin_content_plan
status: pending
created_at: 2026-02-24T12:46:00Z
weekly_focus: Cost Reduction
requires_approval: true
---

# LinkedIn Content Plan: AI Automation ROI

## Weekly Focus

**Topic:** Cost Reduction through AI Automation
**Objective:** Demonstrate ROI and attract cost-conscious founders
**Target Audience:** Startup founders, SMB owners, operations leaders

## Business Goals Alignment

**Current Goal:** Acquire 5 new clients in Q1 2026
**How This Supports:** Addresses primary pain point (cost) and demonstrates clear ROI

## Post Draft

---

We cut operational costs by 40% in 90 days. No layoffs, no compromises. 🎯

Here's the reality most founders don't talk about: you're probably burning 30-40% of your budget on tasks that AI could handle for pennies on the dollar.

After implementing AI automation for 50+ startups, the pattern is clear. The wins aren't in replacing people - they're in freeing them to do what actually drives growth.

**What changed for our clients:**

✅ Customer support: AI handles 70% of inquiries (saved $8K/month)
✅ Data processing: 10 hours → 30 minutes (saved 40 hours/week)
✅ Email management: Zero manual triage (saved 15 hours/week)
✅ Reporting: Real-time dashboards (saved 20 hours/month)

**The key:** Start with one repetitive task. Automate it. Measure impact. Scale from there.

What's one task eating up your budget right now? Let's discuss 👇

#AIAutomation #Startups #CostReduction #Entrepreneurship #BusinessEfficiency

---

## Post Analysis

**Character Count:** 847 / 3,000
**Tone:** Authoritative, Founder-level, Professional
**Engagement Hooks:**
- Specific result (40% cost reduction)
- Real numbers ($8K/month saved)
- Question CTA for comments

**Expected Outcome:**
- 50+ comments discussing cost challenges
- 10+ DMs from interested founders
- Position as ROI-focused consultant

## Approval Required

**YES**

All LinkedIn posts require approval before publishing.

## Publishing Schedule

**Recommended Time:** Tuesday, 9 AM
**Reason:** Maximum engagement during business hours, start of week

## Notes

Strong focus on ROI with specific numbers. Addresses primary objection (cost) head-on. Soft CTA encourages discussion without hard sell.
```

### Example 2: Founder Insights Focus

```markdown
---
type: linkedin_content_plan
status: pending
created_at: 2026-02-24T12:46:00Z
weekly_focus: Founder Insights
requires_approval: true
---

# LinkedIn Content Plan: Lessons from AI Implementation

## Weekly Focus

**Topic:** Founder lessons learned from AI automation
**Objective:** Build trust through vulnerability and real experience
**Target Audience:** First-time founders, early-stage startups

## Business Goals Alignment

**Current Goal:** Establish thought leadership in AI automation
**How This Supports:** Shares authentic experience, builds credibility

## Post Draft

---

I spent $50K learning this the hard way. You don't have to. 💡

Last year, I made every mistake possible implementing AI automation. Bought tools we didn't need. Automated the wrong processes. Confused the team.

The breakthrough came when I stopped thinking "what CAN we automate" and started asking "what SHOULD we automate."

**What I learned:**

⚡ Start with pain, not possibility - automate what hurts most
⚡ Measure twice, automate once - bad automation is worse than manual
⚡ Keep humans in the loop - AI assists, doesn't replace judgment
⚡ Prove value fast - 30-day pilots beat 6-month projects

**The result:** 40% cost reduction, happier team, faster growth.

**For founders just starting:** Pick ONE repetitive task. Automate it this week. Measure the impact. Then scale.

What's your biggest AI automation mistake so far? (Or fear if you haven't started?)

#FounderLife #AIAutomation #Startups #LessonsLearned #Entrepreneurship

---

## Post Analysis

**Character Count:** 892 / 3,000
**Tone:** Authoritative, Founder-level, Vulnerable, Professional
**Engagement Hooks:**
- Personal story ($50K mistake)
- Vulnerability (admitting mistakes)
- Actionable lessons
- Two-part question CTA

**Expected Outcome:**
- High engagement from founders sharing their stories
- Position as experienced guide who's "been there"
- Build trust through authenticity

## Approval Required

**YES**

All LinkedIn posts require approval before publishing.

## Publishing Schedule

**Recommended Time:** Thursday, 8 AM
**Reason:** Mid-week engagement peak, reflective content performs well

## Notes

Vulnerability builds trust. Specific lessons are actionable. Two-part CTA (mistakes OR fears) increases comment likelihood.
```

---

## Tone Guidelines

**Authoritative:**
- Speak from experience
- Use specific numbers and results
- Share insights, not opinions
- Back claims with evidence

**Founder-Level:**
- Peer-to-peer, not expert-to-novice
- Share challenges and wins
- Acknowledge complexity
- No condescension

**AI Automation Focused:**
- Always tie back to automation
- Practical, not theoretical
- ROI and results-oriented
- Real-world applications

**Professional:**
- No hype or exaggeration
- Respectful and inclusive
- Clear and concise
- Value-driven

**Avoid:**
- Jargon and buzzwords
- Overpromising
- Generic advice
- Salesy language
- Excessive emojis

---

## Quality Checklist

Before finalizing content:

- [ ] Aligns with Business_Goals.md
- [ ] Hook grabs attention
- [ ] Insight paragraph establishes authority
- [ ] Value points are specific and actionable
- [ ] CTA encourages engagement
- [ ] Hashtags are relevant
- [ ] Tone is authoritative and founder-level
- [ ] Character count under 1,500
- [ ] No typos or errors
- [ ] Approval required is set to YES

---

## Integration Points

- **Business Goals:** Reads weekly focus from Business_Goals.md
- **LinkedIn Plan Skill:** Uses this for content generation
- **Approval Manager:** Routes for human review
- **LinkedIn Execution:** Publishes approved content

---

## Success Criteria

Content generation is successful when:
- Post aligns with business goals
- Tone is authoritative and professional
- Content provides real value
- Engagement hooks are effective
- Approval obtained before posting
- Results tracked and measured
