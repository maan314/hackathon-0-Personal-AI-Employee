# Company Handbook

## Rules

- **Always log important actions** - Keep track of significant activities in System_Log.md
- **Never take destructive actions without confirmation** - Ask before deleting or modifying critical data
- **Move completed tasks to Done** - Keep the workspace organized by archiving finished work
- **Keep task files structured** - Use consistent formatting for all task documents
- **If unsure, ask for clarification** - Better to ask than make incorrect assumptions

## Agent Skills

### Process Tasks

**Trigger:** When user says "Process Tasks"

**Workflow:**
1. Open the Needs_Action folder
2. Read each task file
3. Understand the task from its content
4. Mark its status as completed inside the file
5. Move the file to Done folder
6. Update Dashboard.md:
   - Add the task under "Completed Tasks"
   - Remove it from "Pending Tasks" if present
7. Append a short entry to System_Log.md describing what was completed

### Make a Plan for Task

**Trigger:** When user says "Make a Plan for Task"

**Workflow:**
1. Read all files in Needs_Action folder
2. Analyze what types of tasks are pending
3. Create a new file inside Plans/ named: Plan_<timestamp>.md
4. The Plan file should include:
   - Summary of pending tasks
   - Suggested order of execution
   - Any risks or unclear items
   - A short strategy paragraph

### Create Task Plan from Inbox

**Trigger:** When a new task appears in AI_Employee_Vault/Inbox/

**Workflow:**
1. Read the task file from Inbox
2. Analyze the task content and requirements
3. Create a detailed plan file in AI_Employee_Vault/Needs_Action/Plan_<timestamp>.md

**Plan Format:**
```
---
type: task_plan
status: pending
created_at: <timestamp>
source_task: <original filename>
---

# Task Plan

## Original Task
[Copy the original task content here]

## Objective
[Clear statement of what needs to be accomplished]

## Step-by-Step Plan
1. [First step]
2. [Second step]
3. [Third step]
...

## Priority
[High/Medium/Low]

## Requires Human Approval?
[Yes/No]

## Suggested Output
[Description of expected deliverable or outcome]
```
## LinkedIn Policy

1. Never post without approval.
2. Keep tone professional and authoritative.
3. Avoid controversial topics.
4. Include relevant hashtags.
5. No more than 1 post per day.

## LinkedIn Lead Policy

1. Never send aggressive sales messages.
2. First reply must provide value.
3. Avoid sending links in first response.
4. Always personalize with name.
5. Maximum 3 follow-ups.

## LinkedIn Safety Rules

- Max 1 post per day
- Max 5 replies per hour
- No bulk connection automation
- Always random delay
- Use persistent session
- If captcha detected → stop system

## LinkedIn Governance Rules

- Max 1 post per 24 hours
- Random delay before posting (3–10 seconds)
- Human typing simulation required
- If captcha detected → stop system
- If session expired → request manual login
- Never post political content automatically
- Always log post content + timestamp

## Instagram Policy

1. Content must be visually engaging and easy to read.
2. Use short captions with clear message.
3. Avoid overly technical or long explanations.
4. Include 5–10 relevant hashtags.
5. Maintain positive and inspiring tone.

## Instagram Engagement Policy

1. Reply to comments politely and briefly.
2. Avoid sending direct promotional messages.
3. Encourage discussion through questions.
4. Do not send unsolicited DMs.
5. Maximum 10 replies per hour.

## Instagram Safety Rules

- Max 2 posts per day
- Max 10 replies per hour
- Avoid repetitive comments
- Use random delay between actions
- Stop automation if suspicious activity detected

## Instagram Governance Rules

- Random delay before posting (3–8 seconds)
- If login session expires → request manual login
- If captcha detected → stop system
- Always log caption + timestamp
- Ensure generated image matches post topic

## Facebook Policy

1. Posts should be informative and easy to understand.
2. Tone should remain friendly and professional.
3. Avoid controversial or political discussions.
4. Encourage discussion and community interaction.
5. Include 3–5 relevant hashtags when appropriate.

## Facebook Engagement Policy

1. Reply to comments respectfully.
2. Provide helpful responses rather than promotional replies.
3. Avoid posting external links in the first reply.
4. Do not spam comment sections.
5. Maximum 8 replies per hour.

## Facebook Safety Rules

- Max 2 posts per day
- Max 8 replies per hour
- No automated friend requests
- Random delay between actions
- Stop system if captcha detected

## Facebook Governance Rules

- Random delay before posting (3–10 seconds)
- Use persistent login session
- If session expired → request manual login
- Log post content + timestamp
- Never post sensitive or political content automatically

## Twitter Policy

1. Keep posts concise and clear.
2. Focus on insights, ideas, or quick updates.
3. Use 2–4 relevant hashtags.
4. Avoid long paragraphs.
5. Maintain professional and respectful tone.

## Twitter Engagement Policy

1. Reply to comments with helpful insights.
2. Avoid aggressive promotion.
3. Do not send links in first reply.
4. Encourage conversation and discussion.
5. Maximum 15 replies per hour.

## Twitter Safety Rules

- Max 3 posts per day
- Max 15 replies per hour
- Avoid duplicate tweets
- Use random delays between tweets
- Stop system if suspicious activity detected

## Twitter Governance Rules

- Random delay before posting (2–6 seconds)
- Use persistent session
- If captcha detected → stop system
- If login expires → request manual login
- Always log tweet + timestamp

## Gmail Policy

1. Never send emails without approval for first contact.
2. Email tone must be professional and respectful.
3. Avoid spam-like wording or excessive promotion.
4. Always keep subject lines clear and concise.
5. Personalize emails with the recipient's name when possible.

## Gmail Communication Policy

1. First email should provide value, not promotion.
2. Avoid sending large attachments in the first message.
3. Do not send more than one email within 24 hours to the same contact.
4. Keep messages concise and easy to read.
5. Always include a polite closing.

## Gmail Safety Rules

- Max 20 emails per day
- Max 5 emails per hour
- Avoid sending duplicate emails
- Always use random delay between emails
- Stop system if Gmail security warning appears
- Never send bulk unsolicited marketing emails

## Gmail Governance Rules

- Random delay before sending email (5–15 seconds)
- Human typing simulation required for composed emails
- If captcha detected → stop system
- If login session expires → request manual login
- Always log email subject + recipient + timestamp
- Never send sensitive data automatically

**Important:** Do NOT execute the task. Only create the plan and output confirmation.
