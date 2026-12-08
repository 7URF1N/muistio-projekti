LINK: https://github.com/7URF1N/muistio-projekti

The README explains how to install SecureNotes on Windows, Linux and macOS. The app uses Django and keeps its data in a local SQLite database. Users can write private notes, share a note with other users and save a secret phrase to check later. This report uses the OWASP Top 10 list from 2021. All five problems and their fixes are in the same version of the project. The fixes appear as comments in the code. The tests used fictional accounts and notes.

## FLAW 1: A01:2021 – Broken Access Control

Source: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L68  
Fix: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L70

When Yusuf signs in, he sees his own private notes on the home page. Aleksi has a different list. This makes the notes look private, but the server also needs to check who may read each note when it opens the detail page. The original code looks up a note using only its ID. It leaves out two important questions: who owns this note, and has the owner chosen to share it? The fix adds both checks to the database query. The server shows the note if the signed-in user owns it or if its owner has shared it. Otherwise, it returns HTTP 404, the response for a page that could not be found.

In the first two screenshots, Yusuf opens his own private note. He can read it both times. The change is visible in the query: after the fix, it checks the owner and the sharing setting as well as the ID. A separate test checks what happens to Aleksi. He gets a 404 for Yusuf’s private note and can still read the note Yusuf shared.

Evidence: 
Before: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-1-before-1.png  
After: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-1-after-1.png  
Access check: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-1-after-2.png

## FLAW 2: A02:2021 – Cryptographic Failures

Source: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L84  
Fixes: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L86 and https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L101

Aleksi can save a secret phrase and type it again later to check that it matches. The original app saves exactly what he types. Anyone who gets a copy of the database or a backup could read the phrase without signing in. Django already protects account passwords with a hash. The phrase is a separate piece of data, so it needs its own protection.

The app only needs to answer one question: does the phrase match? It never needs to show Aleksi the original words. The fix uses Django’s `make_password` function to create a hash. The function includes a random value called a salt, so two users who choose the same phrase can have different stored values. When Aleksi enters his phrase again, `check_password` checks it against the stored hash. Both parts of the fix are needed.

The screenshots show the same test phrase saved in two local databases. The first shows the words Aleksi typed. The second shows a PBKDF2 hash. The correct phrase still worked, and a different phrase failed the check. Phrases saved before the fix still need to be updated separately.

Evidence: 
Before: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-2-before-1.png  
After: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-2-after-1.png

## FLAW 3: A03:2021 – Injection

Source: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L73  
Fix: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L75

Yusuf wrote a note about formatting tags. When he opened it, the words “formatting tags” appeared in bold. He had typed the opening and closing tags as part of the sentence, but the browser treated them as instructions for how to display those words.

The cause is a call to `mark_safe` in the note detail view. Django normally handles characters such as angle brackets so the browser displays them as text. Here, the app tells Django that the note body is safe HTML. A note stays in the database, and a shared note opens in another user’s browser. This creates a risk called stored cross-site scripting. Content saved by one person could change what another person sees or cause a script to run when they read the note.

The fix passes the note body to the template as ordinary text. In the second screenshot, Yusuf can see both tags exactly as he typed them. The screenshots show the change in formatting. No script was run in this test.

Evidence: 
Before: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-3-before-1.png  
After: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-3-after-1.png

## FLAW 4: A07:2021 – Identification and Authentication Failures

Source: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L29  
Fix: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L24-L28

The original registration form accepted a password with only three digits. The user could then sign in and open the notes page. Such a short password is easy to guess, even when the database stores its hash. The project already has password rules. The problem is that the registration view calls `create_user` without checking those rules first. The fix calls `validate_password` before saving the account. It also gives Django the new username so it can check whether the password is too similar to it. If a rule fails, the user sees the reason on the form and can try again.

The before screenshot shows `demo_ennen` signed in. After the fix, the same test password was tried with a fresh username, `demo_jalkeen`. The form gave three reasons for rejecting it: the password was too short, too common and made up entirely of numbers. An automated test also checked that a rejected registration created no account and that a strong password still worked. People who already have weak passwords would need to reset them separately.

Evidence: 
Before: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-4-before-1.png  
After: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-4-after-1.png

## FLAW 5: A09:2021 – Security Logging and Monitoring Failures

Source: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L40  
Fix: https://github.com/7URF1N/muistio-projekti/blob/main/notes/views.py#L42

When Aleksi enters the wrong password, he sees a general error on the sign-in page. The server log shows that someone sent the form, but the original log gives no clear sign that the password check failed. A person looking for repeated failed attempts could easily miss them. The fix adds a warning each time a sign-in fails. It records the time and the username entered on the form. It leaves the password out of the log. The message on the page stays general, so it does not tell a visitor whether a username exists.

The screenshots show one failed sign-in before the fix and one after it. Both requests returned HTTP 200 because the server successfully displayed the form with its error message. Only the second log explains that the sign-in failed for Aleksi. The test also checked that the warning contained no password. To use these warnings in practice, a team would need to keep the logs and decide when repeated failures should raise an alert.

Evidence: 
Before: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-5-before-1.png   
After: https://github.com/7URF1N/muistio-projekti/blob/main/screenshots/flaw-5-after-1.png
