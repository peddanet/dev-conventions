# showcase.tape - VHS recording of tools/check.sh for the README of a project
# (dev-conventions handover chapter 2, rule 13).
#
# Copy to docs/images/check.tape, then record from the project root:
#     vhs docs/images/check.tape        -> docs/images/check.gif
# Record with demo data only. The privacy scan of the project reads this
# script as the text source of check.gif (no text recognition needed), so
# nothing private may appear here either. Adjust the final Sleep to the
# duration of the gates on your machine (tools/check.sh prints it).

Output docs/images/check.gif

Require bash
Require git

Set Shell "bash"
Set FontSize 14
Set Width 1280
Set Height 760
Set Padding 16
Set TypingSpeed 40ms

Hide
Type "export PS1='$ ' FORCE_COLOR=1 TEST_WORKERS=free && clear" Enter
Show

Type "tools/check.sh" Sleep 400ms Enter
Sleep 90s
