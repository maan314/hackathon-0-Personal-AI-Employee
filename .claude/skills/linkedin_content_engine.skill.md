# LinkedIn Content Engine Skill

**Skill Type:** Silver Tier - Advanced Content Creation
**Purpose:** Generate high-quality, founder-level LinkedIn posts with strategic content planning

---

## Trigger

When user requests LinkedIn content generation or on scheduled basis

---

## Responsibilities

1. Read Business_Goals.md for strategic alignment
2. Read last 5 LinkedIn posts from Logs to avoid repetition
3. Generate structured, high-authority content
4. Create approval-ready post with metadata
5. Ensure compliance with LinkedIn governance rules

---

## Workflow

### Step 1: Read Business Goals

Read `AI_Employee_Vault/Business_Goals.md` (if exists) to understand:
- Current business objectives
- Target audience
- Key value propositions
- Recent wins or milestones
- Pain points we solve

If file doesn't exist, use default focus: AI Automation for startups

### Step 2: Analyze Recent Posts

Read last 5 LinkedIn posts from `Logs/` directory:
- Check `Logs/*linkedin*.log` and `Logs/*linkedin*.json`
- Extract topics covered
- Identify patterns and themes
- Avoid repetition of recent content

**Repetition Check:**
- Don't repeat same hook style twice in a row
- Vary focus areas (cost, time, scaling, insights)
- Mix content types (stats, stories, lessons)

### Step 3: Generate Content Components

#### A. Hook (1 Line)

**Purpose:** Stop the scroll immediately

**Techniques:**
- Bold statement with specific number
- Provocative question
- Contrarian viewpoint
- Personal story opening

**Examples:**
- "We cut operational costs by 40% in 90 days. Here's how:"
- "Most founders waste 30 hours/week on tasks AI could handle."
- "I spent $50K learning this the hard way. You don't have to."

**Formula:**
```
[Specific Result/Number] + [Timeframe] + [Promise/Intrigue]
```

#### B. Insight Paragraph (3-5 Sentences)

**Purpose:** Establish authority and context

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

#### C. Value Bullet Points (3-5 Points)

**Format:**
```
✅ Point 1: [Specific action or insight with numbers]
✅ Point 2: [Specific action or insight with numbers]
✅ Point 3: [Specific action or insight with numbers]
```

**Guidelines:**
- Each point is actionable
- Include specific numbers/results
- Results-oriented
- Easy to scan

#### D. Call-to-Action (1-2 Lines)

**Preferred Style:** Soft CTA that encourages discussion

**Examples:**
- "What's one task eating up your time? Let's discuss 👇"
- "Which of these would have the biggest impact for you?"
- "What's your biggest automation challenge right now?"

**Avoid:**
- Hard sales pitches
- "DM me" requests
- Aggressive CTAs

#### E. Hashtags (5-8 Tags)

**Strategy:**
- Mix of broad and niche tags
- Industry-relevant
- Professional tone

**Core Tags (Always Include 3-4):**
- #AIAutomation
- #Startups
- #Entrepreneurship
- #FounderLife

**Topic-Specific Tags (Add 2-4):**
- Cost: #CostReduction #LeanStartup #BusinessEfficiency
- Scaling: #ScaleUp #GrowthHacking #StartupGrowth
- Productivity: #Productivity #TimeManagement #Efficiency
- Innovation: #Innovation #FutureOfWork #TechTrends

### Step 4: Assemble Complete Post

**Post Structure:**
```
[Hook - 1 line]

[Insight paragraph - 3-5 sentences]

[Value bullet points - 3-5 points]

[Call-to-action - 1-2 lines]

[Hashtags - 5-8 tags]
```

**Character Limit:** Keep under 1,500 characters for optimal engagement

**Formatting:**
- Short paragraphs (1-3 sentences)
- Line breaks for readability
- Emojis used sparingly (✅ ⚡ 💡 🎯)

### Step 5: Create Content File

Create file: `AI_Employee_Vault/Inbox/linkedin_content_<timestamp>.txt`

**Output Format:**

```markdown
---
type: linkedin_post
created_at: <ISO 8601 timestamp>
auto_post_allowed: false
requires_approval: true
risk_level: low
---

## Content

[Hook]

[Insight paragraph]

[Value bullet points]

[Call-to-action]

[Hashtags]

---

## Metadata

**Topic:** <Focus area>
**Character Count:** <count> / 3,000
**Tone:** Founder-level, Professional, High Authority
**Target Audience:** <Who this is for>
**Expected Outcome:** <What we hope to achieve>

## Compliance Check

- [ ] Aligns with LinkedIn governance rules (max 1 post/day)
- [ ] No controversial or political content
- [ ] Professional and authoritative tone
- [ ] Relevant hashtags included
- [ ] Requires human approval: YES
```

---

## Tone Guidelines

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

**High Authority:**
- Speak from experience
- Use specific numbers and results
- Share insights, not opinions
- Back claims with evidence

**Avoid:**
- Jargon and buzzwords
- Overpromising
- Generic advice
- Salesy language
- Excessive emojis

---

## Content Focus Areas (Rotate Weekly)

1. **Cost Reduction** - How AI automation saves money
2. **Time Savings** - Efficiency and productivity gains
3. **Scaling** - Growing without proportional cost increase
4. **Quality** - Consistency and error reduction
5. **Innovation** - Staying competitive with AI
6. **Case Studies** - Real results and success stories
7. **Industry Trends** - What's happening in AI automation
8. **Founder Insights** - Lessons learned, challenges overcome

---

## Quality Checklist

Before finalizing content:

- [ ] Hook grabs attention immediately
- [ ] Insight paragraph establishes authority
- [ ] Value points are specific and actionable
- [ ] CTA encourages engagement (not hard sell)
- [ ] Hashtags are relevant (5-8 tags)
- [ ] Tone is founder-level and professional
- [ ] Character count under 1,500
- [ ] No repetition from last 5 posts
- [ ] Complies with LinkedIn governance rules
- [ ] Requires approval: YES

---

## LinkedIn Governance Compliance

**Must Follow:**
- Max 1 post per 24 hours
- Random delay before posting (3-10 seconds)
- Human typing simulation required
- Never post political content automatically
- Always log post content + timestamp
- If captcha detected → stop system
- If session expired → request manual login

**Risk Levels:**
- **Low:** Standard business content, no controversy
- **Medium:** Contains numbers/claims that need verification
- **High:** Sensitive topics, requires extra review

**Auto-Post Policy:**
- `auto_post_allowed: false` (always require approval)
- `requires_approval: true` (mandatory human review)

---

## Example Output

```markdown
---
type: linkedin_post
created_at: 2026-02-26T10:20:17Z
auto_post_allowed: false
requires_approval: true
risk_level: low
---

## Content

We cut operational costs by 40% in 90 days. No layoffs, no compromises. 🎯

Here's the reality most founders don't talk about: you're probably burning 30-40% of your budget on tasks that AI could handle for pennies on the dollar.

After implementing AI automation for 50+ startups, the pattern is clear. The wins aren't in replacing people—they're in freeing them to do what actually drives growth.

✅ Customer support: AI handles 70% of inquiries (saved $8K/month)
✅ Data processing: 10 hours → 30 minutes (saved 40 hours/week)
✅ Email management: Zero manual triage (saved 15 hours/week)
✅ Reporting: Real-time dashboards (saved 20 hours/month)

What's one task eating up your budget right now? Let's discuss 👇

#AIAutomation #Startups #CostReduction #Entrepreneurship #BusinessEfficiency #FounderLife #LeanStartup

---

## Metadata

**Topic:** Cost Reduction through AI Automation
**Character Count:** 847 / 3,000
**Tone:** Founder-level, Professional, High Authority
**Target Audience:** Startup founders, SMB owners, operations leaders
**Expected Outcome:** 50+ comments, 10+ DMs, position as ROI-focused expert

## Compliance Check

- [x] Aligns with LinkedIn governance rules (max 1 post/day)
- [x] No controversial or political content
- [x] Professional and authoritative tone
- [x] Relevant hashtags included (7 tags)
- [x] Requires human approval: YES
```

---

## Integration Points

- **Business Goals:** Reads strategic focus from Business_Goals.md
- **Log Analysis:** Checks recent posts to avoid repetition
- **Approval Manager:** Routes to Needs_Approval folder
- **LinkedIn Execution:** Publishes after approval
- **Dashboard:** Updates with content status

---

## Success Criteria

Content generation is successful when:
- Post aligns with business goals (if file exists)
- No repetition from last 5 posts
- Tone is founder-level and authoritative
- Content provides real value
- Engagement hooks are effective
- Compliance with LinkedIn governance rules
- Approval required before posting
- File created in Inbox for processing

---

## Error Handling

**If Business_Goals.md doesn't exist:**
- Use default focus: AI Automation for startups
- Continue with content generation

**If no recent posts found:**
- Skip repetition check
- Generate fresh content

**If Logs directory empty:**
- Proceed with content generation
- Note in metadata: "First post"

---

## Notes

- Always require human approval (never auto-post)
- Keep character count under 1,500 for optimal engagement
- Rotate focus areas to maintain variety
- Use specific numbers and results for credibility
- Soft CTAs perform better than hard sales pitches
- Maximum 1 post per 24 hours per LinkedIn governance rules
