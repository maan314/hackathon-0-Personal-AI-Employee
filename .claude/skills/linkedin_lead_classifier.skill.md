# LinkedIn Lead Classifier Skill

**Skill Type:** Silver Tier - Lead Intelligence & Classification
**Purpose:** Analyze LinkedIn messages and classify leads with intelligent response drafting

---

## Trigger

When a task file with `type: linkedin_message` appears in Needs_Action

---

## Workflow

### Step 1: Read LinkedIn Message

Extract all available information:
- Sender name
- Profile URL
- Message content
- Sender's company/title (if available)
- Connection degree
- Any context clues

### Step 2: Analyze Message Intent

Classify the message into one of five categories:

#### 1. Potential Lead
**Indicators:**
- Mentions specific business problem or pain point
- Asks about services/products
- References budget or timeline
- Expresses interest in collaboration
- Describes current challenges
- Mentions competitors or alternatives

**Examples:**
- "We're struggling with..."
- "Looking for a solution to..."
- "Can you help us with..."
- "What's your pricing for..."
- "We need to improve our..."

#### 2. General Networking
**Indicators:**
- Generic connection request
- Industry discussion
- Event invitation
- Content sharing
- Casual conversation
- No specific ask

**Examples:**
- "Great to connect!"
- "Saw your post about..."
- "Would love to stay in touch"
- "Interesting profile"

#### 3. Spam
**Indicators:**
- Mass message template
- Irrelevant sales pitch
- No personalization
- Generic "opportunity"
- Suspicious links
- Too good to be true offers

**Examples:**
- "Dear Sir/Madam..."
- "Exclusive opportunity..."
- "Make $10k in 30 days..."
- "Click here now..."

#### 4. Recruiter
**Indicators:**
- Job opportunity mention
- Hiring for position
- Talent acquisition
- Career opportunity
- Interview invitation

**Examples:**
- "We have an opening for..."
- "Would you be interested in..."
- "Great fit for our team..."
- "Looking to hire..."

#### 5. Existing Client
**Indicators:**
- References past work
- Mentions ongoing project
- Follow-up on previous conversation
- Known contact

**Examples:**
- "Following up on..."
- "Quick question about our project..."
- "Thanks for the last delivery..."

### Step 3: Score and Assess

**Lead Scoring (1-10):**

**9-10 (Hot Lead):**
- Specific problem mentioned
- Budget/timeline indicated
- Decision-maker role
- Urgent need expressed

**7-8 (Warm Lead):**
- Clear pain point
- Exploring solutions
- Relevant industry
- Some urgency

**5-6 (Cool Lead):**
- General interest
- No specific problem
- Exploratory conversation
- Long-term potential

**3-4 (Low Priority):**
- Vague inquiry
- No clear need
- Unclear fit
- Generic outreach

**1-2 (Not a Lead):**
- Spam
- Irrelevant
- No business potential

### Step 4: Extract Key Information

**For Potential Leads:**

**Pain Point:**
- What problem are they facing?
- What's not working for them?
- What are they trying to achieve?

**Opportunity:**
- How can we help?
- What solution fits their need?
- What's the potential value?

**Context:**
- Company size/industry
- Current situation
- Timeline/urgency
- Budget indicators

### Step 5: Draft Response

**For Potential Leads:**

**Response Structure:**
1. **Acknowledge** - Show you understand their problem
2. **Relate** - Share relevant experience or insight
3. **Offer Value** - Provide helpful information (not a pitch)
4. **Soft CTA** - Suggest next step without pressure

**Tone:**
- Professional but conversational
- Helpful, not salesy
- Consultative approach
- Build trust first

**For Recruiters:**

**Response Structure:**
1. **Thank** - Appreciate the outreach
2. **Status** - Current situation (open/not looking)
3. **Interest** - What would interest you
4. **Next Step** - How to proceed

**For General Networking:**

**Response Structure:**
1. **Acknowledge** - Respond to their message
2. **Engage** - Add value to conversation
3. **Connect** - Build relationship

**For Spam:**
- No response needed
- Mark as ignore

### Step 6: Create Classification Plan

Create file: `Plans/Plan_linkedin_lead_<timestamp>.md`

**Template:**

```markdown
---
type: linkedin_lead_plan
classification: <Potential Lead|General Networking|Spam|Recruiter|Existing Client>
lead_score: <1-10>
requires_reply: <true|false>
requires_approval: true
created_at: <ISO 8601 timestamp>
source_file: <original filename>
---

# LinkedIn Lead Classification: <Sender Name>

## Classification

**Category:** <Classification>
**Lead Score:** <1-10>/10
**Confidence:** <High|Medium|Low>

## Sender Profile

**Name:** <Sender name>
**Profile:** <LinkedIn URL>
**Company:** <Company name if available>
**Title:** <Job title if available>

## Message Analysis

**Original Message:**
<Full message text>

**Key Points:**
- <Point 1>
- <Point 2>
- <Point 3>

## Pain Point (if Potential Lead)

<What problem or challenge they mentioned>

## Opportunity Assessment

**Potential Value:** <High|Medium|Low>
**Fit Score:** <1-10>/10
**Urgency:** <High|Medium|Low>

**Why this is an opportunity:**
<Explanation of potential>

## Objective

<What we want to achieve with this response>

## Reply Draft

---

Hi <First Name>,

<Personalized response based on classification>

<Body paragraphs>

<Soft call-to-action>

Best regards

---

## Next Steps

- [ ] Step 1: <First action>
- [ ] Step 2: <Second action>
- [ ] Step 3: <Third action>

## Approval Required

**YES**

All LinkedIn communications require approval before sending.

## Notes

<Any additional context, considerations, or recommendations>
```

---

## Classification Examples

### Example 1: Hot Lead (Score: 9/10)

```markdown
---
type: linkedin_lead_plan
classification: Potential Lead
lead_score: 9
requires_reply: true
requires_approval: true
created_at: 2026-02-24T12:32:45Z
source_file: linkedin_Sarah_Johnson_20260224.md
---

# LinkedIn Lead Classification: Sarah Johnson

## Classification

**Category:** Potential Lead
**Lead Score:** 9/10
**Confidence:** High

## Sender Profile

**Name:** Sarah Johnson
**Profile:** https://www.linkedin.com/in/sarahjohnson
**Company:** TechStartup Inc.
**Title:** CEO

## Message Analysis

**Original Message:**
"Hi! We're a 20-person startup struggling with customer support automation. Currently spending 40 hours/week on repetitive inquiries. Saw your post about AI automation - do you work with startups? What's your typical engagement look like?"

**Key Points:**
- CEO of 20-person startup (decision-maker)
- Specific pain point: customer support taking 40 hours/week
- Budget indicator: startup scale
- Timeline: immediate need (using "struggling")
- Saw our content (warm introduction)

## Pain Point

Customer support is consuming 40 hours/week on repetitive inquiries, draining resources that should go to product development and growth.

## Opportunity Assessment

**Potential Value:** High
**Fit Score:** 10/10
**Urgency:** High

**Why this is an opportunity:**
- Decision-maker reaching out directly
- Clear, quantifiable pain point (40 hrs/week)
- Perfect fit for AI automation services
- Startup stage = high growth potential
- Already familiar with our content
- Specific ask about engagement model

## Objective

Convert this inquiry into a discovery call to understand their needs and propose AI automation solution.

## Reply Draft

---

Hi Sarah,

Thanks for reaching out! That's a significant time drain - 40 hours/week on support is time your team should be spending on building product and serving customers.

I work with startups exactly like yours. Most see 60-70% reduction in support time within the first month by automating the repetitive stuff - FAQs, ticket routing, basic troubleshooting.

The typical engagement:
1. Quick discovery call (30 min) to understand your support workflow
2. Pilot automation for your top 3 repetitive inquiries
3. Measure impact, then scale from there

No long contracts - we start small and prove value first.

Would a 30-minute call this week work? I'm free Tuesday 2-4 PM or Thursday morning.

Best regards

---

## Next Steps

- [ ] Step 1: Get approval for response
- [ ] Step 2: Send LinkedIn message
- [ ] Step 3: Prepare discovery call questions
- [ ] Step 4: Send calendar link if interested
- [ ] Step 5: Follow up in 48 hours if no response

## Approval Required

**YES**

High-value lead opportunity. Response positions us as helpful consultant, not pushy salesperson.

## Notes

This is a hot lead. Respond within 4 hours to maintain momentum. Prepare case study of similar startup for discovery call.
```

### Example 2: Spam (Score: 1/10)

```markdown
---
type: linkedin_lead_plan
classification: Spam
lead_score: 1
requires_reply: false
requires_approval: false
created_at: 2026-02-24T12:32:45Z
source_file: linkedin_Generic_Seller_20260224.md
---

# LinkedIn Lead Classification: Generic Seller

## Classification

**Category:** Spam
**Lead Score:** 1/10
**Confidence:** High

## Sender Profile

**Name:** Generic Seller
**Profile:** https://www.linkedin.com/in/genericseller
**Company:** Unknown
**Title:** Sales Representative

## Message Analysis

**Original Message:**
"Dear Sir/Madam, I hope this message finds you well. We have an exclusive opportunity to 10x your business with our revolutionary platform. Click here to learn more: [suspicious link]"

**Key Points:**
- Generic greeting (Dear Sir/Madam)
- No personalization
- Vague claims (10x your business)
- Suspicious link
- Mass message template

## Pain Point

None identified - this is spam.

## Opportunity Assessment

**Potential Value:** None
**Fit Score:** 0/10
**Urgency:** None

**Why this is NOT an opportunity:**
- Generic mass message
- No personalization
- Irrelevant to our business
- Suspicious link
- No legitimate business inquiry

## Objective

Ignore and archive.

## Reply Draft

No response needed.

## Next Steps

- [ ] Step 1: Mark message as read
- [ ] Step 2: Archive conversation
- [ ] Step 3: Move task to Done

## Approval Required

**NO**

Ignoring spam does not require approval.

## Notes

Typical spam message. No action needed.
```

### Example 3: Recruiter (Score: N/A)

```markdown
---
type: linkedin_lead_plan
classification: Recruiter
lead_score: N/A
requires_reply: true
requires_approval: true
created_at: 2026-02-24T12:32:45Z
source_file: linkedin_Tech_Recruiter_20260224.md
---

# LinkedIn Lead Classification: Tech Recruiter

## Classification

**Category:** Recruiter
**Lead Score:** N/A (not a business lead)
**Confidence:** High

## Sender Profile

**Name:** Jane Smith
**Profile:** https://www.linkedin.com/in/janesmith
**Company:** TechRecruiting Co.
**Title:** Senior Technical Recruiter

## Message Analysis

**Original Message:**
"Hi! I came across your profile and was impressed by your AI automation experience. We're hiring for a Senior AI Engineer role at a well-funded startup in SF. $180-220k + equity. Would you be open to a quick chat?"

**Key Points:**
- Legitimate recruiter outreach
- Specific role mentioned
- Compensation range provided
- Professional approach
- Relevant to background

## Objective

Politely decline or express interest based on current status.

## Reply Draft

---

Hi Jane,

Thanks for reaching out! I appreciate you thinking of me.

I'm currently focused on building my AI automation consulting practice and not actively looking for full-time roles right now.

That said, I'm always open to hearing about interesting opportunities. If the role allows for remote/contract work or consulting arrangements, I'd be happy to chat.

Feel free to send over more details and we can see if there's a fit.

Best regards

---

## Next Steps

- [ ] Step 1: Get approval for response
- [ ] Step 2: Send LinkedIn message
- [ ] Step 3: If they respond with details, evaluate opportunity
- [ ] Step 4: Archive if not interested

## Approval Required

**YES**

Professional communication requires approval.

## Notes

Standard recruiter outreach. Response keeps door open without committing.
```

---

## Quality Checklist

Before finalizing classification:

- [ ] Message intent correctly identified
- [ ] Lead score is justified
- [ ] Pain point clearly extracted (if applicable)
- [ ] Opportunity assessment is accurate
- [ ] Reply draft is personalized
- [ ] Tone is appropriate for classification
- [ ] Next steps are actionable
- [ ] Approval requirement is correct

---

## Integration Points

- **LinkedIn Watcher:** Detects messages, triggers this skill
- **LinkedIn Plan Skill:** Uses classification for response planning
- **Approval Manager:** Routes high-value leads for review
- **CRM Integration:** Log leads and opportunities

---

## Success Criteria

Lead classification is successful when:
- Message category correctly identified
- Lead score accurately reflects potential
- Pain points clearly extracted
- Response draft is personalized and effective
- Opportunity value properly assessed
- Complete audit trail maintained
