# LinkedIn Reply Approval Skill

**Skill Type:** Silver Tier - Human-in-the-Loop for LinkedIn Communications
**Purpose:** Create approval requests for LinkedIn message replies

---

## Trigger

When a LinkedIn lead classification plan indicates `requires_reply: true`

---

## Workflow

### Step 1: Read Classification Plan

Extract required information:
- Sender name
- Profile URL
- Classification category
- Lead score
- Original message
- Reply draft
- Conversation context
- Opportunity assessment

### Step 2: Validate Reply Requirements

Check if reply is needed:
- `requires_reply: true` in plan metadata
- Reply draft exists
- Classification is not "Spam"
- Sender information is complete

### Step 3: Create Approval Request

Create file in `AI_Employee_Vault/Needs_Approval/`

**Filename Format:** `linkedin_reply_<sender_name>_<timestamp>.md`

**Template:**

```markdown
---
type: linkedin_reply_approval
status: pending
created_at: <ISO 8601 timestamp>
sender: <Sender name>
profile_url: <LinkedIn profile URL>
classification: <Lead category>
lead_score: <1-10 or N/A>
requires_approval: true
source_plan: <Plan filename>
---

# LinkedIn Reply Approval: <Sender Name>

## Sender Information

**Name:** <Sender name>
**Profile:** <LinkedIn profile URL>
**Company:** <Company if available>
**Title:** <Job title if available>
**Classification:** <Potential Lead|General Networking|Recruiter|Existing Client>
**Lead Score:** <Score>/10

## Conversation Context

**Original Message:**
<Full original message from sender>

**Our Analysis:**
<Brief summary of classification and opportunity>

## Reply Draft

---

<Full reply draft from classification plan>

---

## Why This Reply

<Explanation of reply strategy and objectives>

## Expected Outcome

<What we hope to achieve with this reply>

## Approval Criteria

This reply requires approval because:
- [ ] External LinkedIn communication
- [ ] Represents personal/company brand
- [ ] <Additional reason if applicable>

## Instructions for Human

**To approve and send:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

**To edit reply:** Modify the "Reply Draft" section above, then move to Approved

---

## Human Decision

[Add APPROVED or REJECTED here]

[Add any notes or modifications here]
```

### Step 4: Log Approval Request

Log the approval request creation:
- Timestamp
- Sender name
- Classification
- Lead score
- Approval file path

### Step 5: Wait for Human Decision

The approval request stays in `Needs_Approval/` until:
- Human moves to `Approved/` → Proceed with sending
- Human moves to `Rejected/` → Cancel reply
- Human edits and moves to `Approved/` → Send modified version

---

## Approval Request Examples

### Example 1: Hot Lead Reply

```markdown
---
type: linkedin_reply_approval
status: pending
created_at: 2026-02-24T12:42:15Z
sender: Sarah Johnson
profile_url: https://www.linkedin.com/in/sarahjohnson
classification: Potential Lead
lead_score: 9
requires_approval: true
source_plan: Plans/Plan_linkedin_lead_20260224_124200.md
---

# LinkedIn Reply Approval: Sarah Johnson

## Sender Information

**Name:** Sarah Johnson
**Profile:** https://www.linkedin.com/in/sarahjohnson
**Company:** TechStartup Inc.
**Title:** CEO
**Classification:** Potential Lead
**Lead Score:** 9/10

## Conversation Context

**Original Message:**
"Hi! We're a 20-person startup struggling with customer support automation. Currently spending 40 hours/week on repetitive inquiries. Saw your post about AI automation - do you work with startups? What's your typical engagement look like?"

**Our Analysis:**
Hot lead - CEO of startup with specific pain point (40 hrs/week on support). Decision-maker, clear problem, immediate need. Perfect fit for AI automation services. High potential value.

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

## Why This Reply

**Strategy:**
- Acknowledge pain point immediately
- Provide social proof (60-70% reduction)
- Show understanding of startup needs (no long contracts)
- Clear, simple engagement process
- Soft CTA with specific availability

**Tone:**
- Consultative, not salesy
- Helpful and understanding
- Professional but conversational
- Builds trust before asking for commitment

## Expected Outcome

**Primary Goal:** Schedule discovery call
**Secondary Goal:** Position as trusted advisor
**Success Metric:** Response with interest in call

## Approval Criteria

This reply requires approval because:
- [x] External LinkedIn communication
- [x] Represents personal/company brand
- [x] High-value lead opportunity
- [x] Proposes business engagement

## Instructions for Human

**To approve and send:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

**To edit reply:** Modify the "Reply Draft" section above, then move to Approved

---

## Human Decision

[Add APPROVED or REJECTED here]

[Add any notes or modifications here]
```

### Example 2: Networking Reply

```markdown
---
type: linkedin_reply_approval
status: pending
created_at: 2026-02-24T12:42:15Z
sender: Mike Chen
profile_url: https://www.linkedin.com/in/mikechen
classification: General Networking
lead_score: 5
requires_approval: true
source_plan: Plans/Plan_linkedin_lead_20260224_124205.md
---

# LinkedIn Reply Approval: Mike Chen

## Sender Information

**Name:** Mike Chen
**Profile:** https://www.linkedin.com/in/mikechen
**Company:** Tech Corp
**Title:** Product Manager
**Classification:** General Networking
**Lead Score:** 5/10

## Conversation Context

**Original Message:**
"Great post about AI automation! I'm exploring similar topics in my role. Would love to connect and exchange ideas."

**Our Analysis:**
General networking - no specific ask or pain point. Product Manager at established company. Could be future opportunity or referral source. Worth maintaining relationship.

## Reply Draft

---

Hi Mike,

Thanks for connecting! Always great to meet someone else exploring AI automation.

I'd be happy to exchange ideas. What aspects of AI automation are you most interested in? I'm particularly focused on operational efficiency and cost reduction for startups and SMBs.

Feel free to reach out anytime if you want to discuss specific use cases or challenges.

Best regards

---

## Why This Reply

**Strategy:**
- Acknowledge connection
- Show openness to conversation
- Ask engaging question
- Keep door open for future
- No hard ask or pressure

**Tone:**
- Friendly and open
- Professional
- Collaborative
- Low-key

## Expected Outcome

**Primary Goal:** Maintain relationship
**Secondary Goal:** Learn about their interests
**Success Metric:** Continued conversation or future contact

## Approval Criteria

This reply requires approval because:
- [x] External LinkedIn communication
- [x] Represents personal/company brand

## Instructions for Human

**To approve and send:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

**To edit reply:** Modify the "Reply Draft" section above, then move to Approved

---

## Human Decision

[Add APPROVED or REJECTED here]

[Add any notes or modifications here]
```

### Example 3: Recruiter Reply

```markdown
---
type: linkedin_reply_approval
status: pending
created_at: 2026-02-24T12:42:15Z
sender: Jane Smith
profile_url: https://www.linkedin.com/in/janesmith
classification: Recruiter
lead_score: N/A
requires_approval: true
source_plan: Plans/Plan_linkedin_lead_20260224_124210.md
---

# LinkedIn Reply Approval: Jane Smith

## Sender Information

**Name:** Jane Smith
**Profile:** https://www.linkedin.com/in/janesmith
**Company:** TechRecruiting Co.
**Title:** Senior Technical Recruiter
**Classification:** Recruiter
**Lead Score:** N/A (not a business lead)

## Conversation Context

**Original Message:**
"Hi! I came across your profile and was impressed by your AI automation experience. We're hiring for a Senior AI Engineer role at a well-funded startup in SF. $180-220k + equity. Would you be open to a quick chat?"

**Our Analysis:**
Legitimate recruiter outreach for full-time role. Professional approach with specific details. Not currently looking for full-time work, but worth maintaining relationship.

## Reply Draft

---

Hi Jane,

Thanks for reaching out! I appreciate you thinking of me.

I'm currently focused on building my AI automation consulting practice and not actively looking for full-time roles right now.

That said, I'm always open to hearing about interesting opportunities. If the role allows for remote/contract work or consulting arrangements, I'd be happy to chat.

Feel free to send over more details and we can see if there's a fit.

Best regards

---

## Why This Reply

**Strategy:**
- Polite and professional
- Clear about current status
- Keeps door open
- Suggests alternative arrangement
- No hard rejection

**Tone:**
- Professional
- Appreciative
- Open but clear on boundaries

## Expected Outcome

**Primary Goal:** Maintain recruiter relationship
**Secondary Goal:** Explore consulting opportunities
**Success Metric:** Continued dialogue or future opportunities

## Approval Criteria

This reply requires approval because:
- [x] External LinkedIn communication
- [x] Represents personal/company brand
- [x] Career-related communication

## Instructions for Human

**To approve and send:** Move this file to `AI_Employee_Vault/Approved/`

**To reject:** Move this file to `AI_Employee_Vault/Rejected/`

**To edit reply:** Modify the "Reply Draft" section above, then move to Approved

---

## Human Decision

[Add APPROVED or REJECTED here]

[Add any notes or modifications here]
```

---

## Quality Checklist

Before creating approval request:

- [ ] Reply draft is complete and well-written
- [ ] Sender information is accurate
- [ ] Conversation context is clear
- [ ] Strategy explanation is provided
- [ ] Expected outcome is defined
- [ ] Approval criteria are listed
- [ ] Instructions are clear

---

## Integration Points

- **LinkedIn Lead Classifier:** Provides classification and reply draft
- **Approval Manager:** Manages approval workflow
- **LinkedIn Execution:** Sends approved replies
- **Orchestrator:** Coordinates the workflow

---

## Workflow After Approval

**If Approved:**
1. File moved to `Approved/`
2. LinkedIn execution skill detects approved reply
3. Reply sent via LinkedIn (browser-mcp or manual)
4. Conversation logged
5. Files moved to `Done/`

**If Rejected:**
1. File moved to `Rejected/`
2. No reply sent
3. Conversation archived
4. Files moved to `Done/`

**If Edited:**
1. Human modifies reply draft in file
2. Human moves to `Approved/`
3. Modified reply sent
4. Original and modified versions logged

---

## Success Criteria

Reply approval is successful when:
- Approval request is clear and complete
- Human can make informed decision
- Reply draft is ready to send
- Conversation context is preserved
- Complete audit trail maintained
