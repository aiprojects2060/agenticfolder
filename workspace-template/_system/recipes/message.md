# Message - send or post something to people

Use when: the person asks to email a group, message a client, or post on a channel.
Reads: `4_work/_about.md`, `_system/templates/brief.md`, `_system/templates/check.md`, the one note that holds the people, and the voice standard if there is one
Do NOT load: other notes, other work folders, anything in `1_sources/`.
Writes: one folder in `4_work/`

The AI tool needs its own connection to the service: mail, chat or social. With no connection, do steps 1 to 5 and give the person the text and the list to send themselves.

## Steps

1. Create the work folder and its `1_brief.md`, as in step 1 of `_system/recipes/document.md`. Under Parts, list `recipients.md` and `message.md`.
2. Build the recipient list from the one note that holds those people. Write it to `2_result/recipients.md` in the work folder, one line per person, with the address and the name of the note it came from. Leave out each person the note marks as not to be contacted.
3. Write the message to `2_result/message.md` in the work folder. Write one version, unless the person asks for one per recipient.
4. Check the message and seal it, as in steps 5 and 6 of `_system/recipes/document.md`. Set `status: checked`.
5. Show the person: the service, the sender account, the number of recipients, the first three and the last three recipients, and the full text.

**Stop.** The person says yes to exactly this. A change to the text or to the list needs step 4 again and a new yes. No default: with no person, nothing is sent and the work ends here with `status: checked`.

6. Write `Released: {the date} by {the person's name}` in `3_check.md`. Send through the tool's connection to that service. Use no other route.
7. Write `4_sent.md` in the work folder: the date and time, the service, how many were sent, and each failure. Set `status: sent`.
8. Update `4_work/_index.md` and `STATE.md`.

Never use this recipe to pay or move money, or to enter a password.

## Done when

`4_sent.md` exists and its count matches `2_result/recipients.md`, or it names each recipient that failed.
