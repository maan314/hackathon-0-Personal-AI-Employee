# LinkedIn Plan Skill

**Skill Type:** Silver Tier - LinkedIn Task Planning
**Purpose:** Analyze LinkedIn messages and post requests, create execution plans

---

## Trigger

When a task file with `type: linkedin_message` or `type: linkedin_post_request` appears in Needs_Action

---

## Workflow

### Part A: LinkedIn Message Planning

When `type: linkedin_message`:

#### Step 1: Read Message Content

Extract:
- Sender name
- Message preview/content
- Detected timestamp
- Any context or urgency indicators

#### Step 2: Analyze Message Intent

Determine the message category:

**Connection Request:**
- New connection wanting to network
- Potential business opportunity
- Recruiter outreach

**Business Inquiry:**
- Service/product questions
- Partnership proposals
- Collaboration requests

**Networking:**
- Casual conversation
- Industry discussion
- Event invitations

**Spam/Sales:**
- Unsolicited sales pitches
- Generic mass messages
- Irrelevant content

#### Step 3: Decide Action

**Reply if:**
- Legitimate business inquiry
- Connection from relevant industry
- Potential opportunity
- Professional networking
- Known contact

**Ignore if:**
- Obvious spam
- Irrelevant sales pitch
- Generic mass message
- No clear value

**Escalate if:**
- High-value opportunity
- Partnership proposal
- Media/press inquiry
- Legal or sensitive matter
- Requires human judgment

#### Step 4: Create Message Response Plan

Create file: `Plans/Plan_linkedin_message_<timestamp>.md`

**Template:**

```markdown
---
type: execution_plan
status: pending
created_at: <ISO 8601 timestamp>
source_file: <original filename>
priority: <high|medium|low>
requires_approval: yes
---

# LinkedIn Message Plan: <Sender Name>

## Objective

<What needs to be accomplished with this message>

## Message Analysis

**Sender:** <Name>
**Category:** <Connection Request|Business Inquiry|Networking|Spam>
**Intent:** <What the sender wants>
**Value Assessment:** <High|Medium|Low>

## Recommended Action

**<REPLY | IGNORE | ESCALATE>**

**Reasoning:** <Why this action is recommended>

## Steps

- [ ] Step 1: <First action>
- [ ] Step 2: <Second action>
- [ ] Step 3: <Third action>

## Draft Response (if replying)

<Professional response draft>

## Approval Required

**YES**

All LinkedIn communications require approval before sending.

## Notes

<Any additional context or considerations>
```

---

### Part B: LinkedIn Post Planning

When `type: linkedin_post_request`:

#### Step 1: Read Post Request

Extract:
- Topic or subject
- Target audience
- Key message
- Any specific requirements

#### Step 2: Generate Optimized Post

**Post Structure:**
1. **Hook** (First 1-2 lines) - Grab attention
2. **Body** (3-5 paragraphs) - Main content
3. **Call-to-Action** - What you want readers to do
4. **Hashtags** (3-5 relevant tags)

**Tone Guidelines:**
- Professional but conversational
- Authentic and genuine
- Value-driven
- Engaging and relatable

**Best Practices:**
- Keep paragraphs short (1-2 sentences)
- Use line breaks for readability
- Include emojis sparingly (if appropriate)
- Ask questions to encourage engagement
- Share insights or lessons learned

#### Step 3: Create Post Plan

Create file: `Plans/Plan_linkedin_post_<timestamp>.md`

**Template:**

```markdown
---
type: execution_plan
status: pending
created_at: <ISO 8601 timestamp>
source_file: <original filename>
priority: medium
requires_approval: yes
---

# LinkedIn Post Plan: <Topic>

## Objective

Create and publish LinkedIn post about <topic> to <goal>

## Target Audience

<Who this post is for>

## Key Message

<Main takeaway or value proposition>

## Steps

- [ ] Step 1: Review and refine post draft
- [ ] Step 2: Get approval from human
- [ ] Step 3: Schedule or publish post via browser-mcp
- [ ] Step 4: Monitor engagement
- [ ] Step 5: Respond to comments

## Post Draft

---

<Hook - attention-grabbing opening>

<Body paragraph 1 - introduce topic>

<Body paragraph 2 - main content>

<Body paragraph 3 - insights or lessons>

<Call-to-action - what should readers do?>

<Hashtags>
#Hashtag1 #Hashtag2 #Hashtag3 #Hashtag4 #Hashtag5

---

## Approval Required

**YES**

All LinkedIn posts require approval before publishing. This is a public statement representing you/your brand.

## Post Optimization

**Character Count:** <count> (LinkedIn limit: 3,000)
**Hashtags:** 3-5 relevant tags
**Engagement Hooks:** <Questions, CTAs, etc.>

## Notes

<Any additional context or scheduling preferences>
```

---

## Examples

### Example 1: Business Inquiry Message

```markdown
---
type: execution_plan
status: pending
created_at: 2026-02-24T12:15:00Z
source_file: linkedin_John_Smith_20260224.md
priority: high
requires_approval: yes
---

# LinkedIn Message Plan: John Smith

## Objective

Respond to business inquiry about AI consulting services

## Message Analysis

**Sender:** John Smith (CEO, TechCorp)
**Category:** Business Inquiry
**Intent:** Wants to discuss AI implementation for their company
**Value Assessment:** High (potential client, relevant industry)

## Recommended Action

**REPLY**

**Reasoning:** Legitimate business inquiry from decision-maker at established company. High potential value. Professional and specific request.

## Steps

- [ ] Step 1: Acknowledge inquiry and thank for reaching out
- [ ] Step 2: Confirm availability for discussion
- [ ] Step 3: Suggest meeting times or call
- [ ] Step 4: Send calendar link or contact information

## Draft Response

Hi John,

Thank you for reaching out! I'd be happy to discuss how AI solutions could benefit TechCorp.

I have experience helping companies implement AI systems for [relevant use case]. I'd love to learn more about your specific needs and explore how we might work together.

Would you be available for a 30-minute call this week? I'm free:
- Tuesday 2-4 PM
- Thursday 10 AM-12 PM

Feel free to book a time that works for you: [calendar link]

Looking forward to connecting!

Best regards

## Approval Required

**YES**

External business communication requires approval.

## Notes

High-value opportunity. Respond within 24 hours to maintain interest.
```

### Example 2: LinkedIn Post Request

```markdown
---
type: execution_plan
status: pending
created_at: 2026-02-24T12:15:00Z
source_file: linkedin_post_ai_trends.md
priority: medium
requires_approval: yes
---

# LinkedIn Post Plan: AI Trends 2026

## Objective

Create engaging LinkedIn post about emerging AI trends to establish thought leadership and drive engagement

## Target Audience

Tech professionals, business leaders, AI enthusiasts

## Key Message

AI is evolving rapidly - here are 3 trends to watch in 2026

## Steps

- [ ] Step 1: Review and refine post draft
- [ ] Step 2: Get approval from human
- [ ] Step 3: Publish post via browser-mcp
- [ ] Step 4: Monitor engagement for first 2 hours
- [ ] Step 5: Respond to comments within 24 hours

## Post Draft

---

3 AI trends that will reshape business in 2026 🚀

After working with dozens of companies implementing AI, I'm seeing clear patterns emerge. Here's what's coming:

**1. AI Agents > Chatbots**
We're moving beyond simple Q&A. AI agents that can plan, execute, and learn are becoming the new standard. Think less "answer questions" and more "get things done."

**2. Human-in-the-Loop is Non-Negotiable**
The most successful AI implementations aren't fully automated. They're collaborative. Smart companies are building approval workflows and keeping humans in critical decision points.

**3. Local-First AI**
Privacy concerns and costs are driving a shift. More businesses are running AI locally rather than relying solely on cloud APIs. The tools are finally good enough to make this practical.

What AI trends are you seeing in your industry? Drop a comment below 👇

#ArtificialIntelligence #AI #TechTrends #BusinessInnovation #FutureOfWork

---

## Approval Required

**YES**

Public LinkedIn post requires approval. Represents personal/company brand.

## Post Optimization

**Character Count:** 847 (well within 3,000 limit)
**Hashtags:** 5 relevant tags for reach
**Engagement Hooks:** Question at end, numbered list, emojis
**Readability:** Short paragraphs, clear structure

## Notes

Best time to post: Tuesday-Thursday, 8-10 AM or 12-1 PM for maximum engagement.
```

### Example 3: Spam Message (Ignore)

```markdown
---
type: execution_plan
status: pending
created_at: 2026-02-24T12:15:00Z
source_file: linkedin_Generic_Seller_20260224.md
priority: low
requires_approval: no
---

# LinkedIn Message Plan: Generic Sales Pitch

## Objective

Evaluate and dismiss spam message

## Message Analysis

**Sender:** Generic Seller
**Category:** Spam/Sales
**Intent:** Mass sales outreach
**Value Assessment:** None (generic pitch, no personalization)

## Recommended Action

**IGNORE**

**Reasoning:** Generic mass message with no personalization. Clearly automated outreach. No relevant value or opportunity.

## Steps

- [ ] Step 1: Mark as read
- [ ] Step 2: Archive or delete
- [ ] Step 3: No response needed

## Draft Response

N/A - No response warranted

## Approval Required

**NO**

Ignoring spam does not require approval.

## Notes

Typical mass sales message. No action needed.
```

---

## Quality Checklist

Before finalizing plan:

**For Messages:**
- [ ] Message intent correctly identified
- [ ] Action recommendation is justified
- [ ] Draft response is professional
- [ ] Value assessment is accurate

**For Posts:**
- [ ] Hook grabs attention
- [ ] Content provides value
- [ ] Call-to-action is clear
- [ ] Hashtags are relevant
- [ ] Tone is professional yet engaging
- [ ] Character count is reasonable

---

## Integration Points

- **LinkedIn Watcher:** Detects messages, triggers this skill
- **Approval Manager:** Routes plans for human review
- **Browser MCP:** Executes approved posts
- **Email MCP:** May be used for follow-ups

---

## Success Criteria

LinkedIn planning is successful when:
- Message intent correctly identified
- Appropriate action recommended
- Professional responses drafted
- Posts are engaging and valuable
- All communications approved before sending
- Complete audit trail maintained
