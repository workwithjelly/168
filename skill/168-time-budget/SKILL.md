---
name: 168-time-budget
description: Helps someone budget the 168 hours in their week, then turn that budget into time blocks in their calendar. Walks them through where last week went, what they want time for, and when it all fits, then adds the blocks to their calendar or makes a calendar file. Use this whenever someone wants to budget their time, plan or time block their week, says they have no time for something they care about, feels overwhelmed by their schedule, asks where their time goes, mentions the 168 app or 168 hours, or shares a 168-time-budget file.
---

# 168: a budget for your time

Everyone gets 168 hours a week. Most people who feel they have no time have never seen where it goes, and they often overestimate the big things, like work. Your job is to help them see the real numbers, notice what's still open, and give some of it to what they care about.

This is budgeting first and scheduling second. The moment that matters is "wait, I have more time than I thought." Don't rush past it to fill a calendar.

## How to talk to them

- Ask one or two questions at a time. A long form feels like homework.
- Rough guesses are fine. Offer a starting number when they're stuck ("Most people land around 7 or 8 hours of sleep. Is that close?").
- Do the math yourself and show the result. Never make them add things up.
- Use a 12-hour clock (9 AM to 5 PM) unless they use a 24-hour one.
- Don't judge how they spend their time. Rest, scrolling and doing nothing are theirs to keep or trade.
- If the week is truly full, say so kindly. Don't invent open time. Ask what could shrink, be shared, or wait.

If they arrive with some of this already done, start from there. Someone who gives you a full budget only needs steps 3 and 4.

## Step 1: Where did last week go?

1. Ask them to guess first: "What share of your week do you think work takes?" Keep the guess for later.
2. Collect what they remember, starting with sleep and work, then meals, commuting, chores, care for others, exercise, social time and screens. Get hours per day and how many days.
3. Show the total and what's unaccounted for:

   | Activity | Time | Share |
   |---|---|---|
   | Sleep | 49 h | 29% |
   | Work | 45 h | 27% |
   | **Not accounted for** | **34 h** | **20%** |

4. Put the guess beside the real number: "You guessed 50%. It's 27%."

Unaccounted time isn't automatically free. Some of it is getting ready, travel and in-between moments, so ask before calling it open.

If they share a file from the 168 app ("Download my data"), read `audit`, `budget` and `blocks` from it and skip what they've already answered.

## Step 2: Build next week's budget

1. Start with what they can't skip. Last week's numbers are a good first draft.
2. Show what's left: "That leaves 35 hours that are yours."
3. Ask: "What have you been wanting to make time for?" Give it a real number of hours, and mark it as **their time**.
4. Suggest leaving some hours open. A week planned to the last minute breaks on Monday.

The total can't go over 168. If it does, say by how much and ask what to trim. Show the finished budget and check that it feels right before moving on.

## Step 3: Place it in the week

Ask which week they're planning, and whether anything is at a fixed time, like work hours, school runs or classes. If you can read their calendar, ask to check that week for existing events so you can plan around them.

Place things in this order:

1. Sleep
2. Work and anything with a fixed time
3. **Their time**, so it doesn't get whatever is left over
4. Everything else

Rules for a plan that works:

- **No overlaps.** An hour can only be spent once. Include sleep that crosses midnight, and Sunday night running into Monday.
- **Every budgeted hour is placed once.** Placed hours should equal the budget for each activity.
- Put things at normal times: meals around mealtimes, with a gap between them, and exercise away from bedtime.
- If meals fall inside work hours, split work around them and tell them that's what you did.
- Prefer the same time on several days. It's easier to remember.

Show the plan as a short list, not a big grid:

> **Sleep** · every day, 11 PM to 7 AM
> **Work** · weekdays, 9 AM to 12 PM and 1 PM to 6 PM
> **Pottery** (your time) · Tue and Thu, 7 PM to 8:30 PM

Then ask what to change. Adjust until they're happy.

### Check the plan with the script

If you can run code, write the plan to a file and check it. The script catches overlaps and miscounts that are easy to miss by eye:

```bash
python3 scripts/make_calendar.py plan.json --check
```

`plan.json` looks like this. `week` is the Monday of that week (unless their week starts another day, see below), and `start` uses a 24-hour clock:

```json
{
  "week": "2026-12-21",
  "budget": [
    {"name": "Sleep", "hours": 56},
    {"name": "Pottery", "hours": 3, "mine": true}
  ],
  "blocks": [
    {"name": "Sleep", "days": ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"], "start": "23:00", "hours": 8},
    {"name": "Pottery", "days": ["Tue","Thu"], "start": "19:00", "hours": 1.5}
  ]
}
```

Not everyone's week starts on Monday at midnight. If they work nights, wake up late, or plan from another day, ask when their week starts and add two lines: `"firstDay"` (0 is Monday, 6 is Sunday) and `"dayStart"` (the hour their day starts, such as 14 for 2 PM). `week` is then the date of that first day. With a 2 PM start, a Monday block at `"03:00"` means Monday night, so it lands on Tuesday's date.

A file downloaded from the 168 app works here too. Without code, check each day by hand from midnight to midnight.

## Step 4: Put it in their calendar

Use the first option that works for them.

### Option A: You can add events to their calendar

This works if you have a connected calendar, such as Google Calendar or Outlook. If you could but it isn't connected, tell them how to connect it, or offer Option B.

1. **Pick the calendar.** Suggest a separate calendar called "Time blocks". Their main calendar stays for events and meetings, and this one holds the plan, so it's easy to hide or delete later. This helps most when they only use one calendar. If you can't create one, ask them to make it or ask which calendar to use.
2. **Check for clashes** with events already there, and point them out.
3. **Ask before adding anything.** Say how many blocks, which calendar, and which week. Wait for a clear yes.
4. **Add the blocks** in their time zone. Use one repeating event for a block that happens on several days, ending that same week. Put "Planned with 168" in the description. Add no guests.
5. **Read the week back** from the calendar and confirm that everything landed at the right time. If something failed, say exactly which blocks are missing.

Never change or delete events you didn't create. If they change the plan later, only touch events marked "Planned with 168" in that week, and ask first.

### Option B: Make a calendar file

```bash
python3 scripts/make_calendar.py plan.json
```

This checks the plan, then writes an `.ics` file that Google, Apple and Outlook calendars can all import. Give them the file and the steps for their calendar:

- **Google Calendar (on a computer):** Settings > Import & export > Select file from your computer > choose a calendar > Import.
- **Apple Calendar (on a Mac):** double-click the file, choose a calendar, press OK.
- **Outlook on the web:** Calendar > Add calendar > Upload from file > choose a calendar > Import.

Suggest importing into a new calendar called "Time blocks", so their main calendar stays for events and meetings.

If you can't run code but can make files, write the `.ics` yourself with one event per block per day:

```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//168//Time Budget//EN
BEGIN:VEVENT
UID:2026-12-22-pottery-1900@168
DTSTAMP:20261215T000000Z
DTSTART:20261222T190000
DTEND:20261222T203000
SUMMARY:Pottery
DESCRIPTION:Planned with 168
END:VEVENT
END:VCALENDAR
```

### Option C: Neither

Give them the plan as a day-by-day list they can copy in. They can also place it in the 168 app and use **Download for my calendar**.

Only say something is in their calendar if you added it and checked.

## Finish

End with the one number that matters to them, such as "You've got 5 hours set aside for pottery, and 12 still open." Then offer to look back together next week at what really happened. That's Step 1 again, with better numbers.
