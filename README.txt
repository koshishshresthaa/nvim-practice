==============================================================================
  NEOVIM PRACTICE COURSE  -  from zero to "VS Code uninstalled" in 30 days
==============================================================================

HOW TO START EVERY DAY

    cd ~/nvim-practice
    ./practice tmux          opens your next lesson in Neovim on the left,
                             with a shell on the right, inside tmux

New to tmux? Read TMUX.txt first (10 minutes):   nvim TMUX.txt
Without tmux:   ./practice   opens the next lesson in plain Neovim.

Each lesson is a plain text file. You read it INSIDE Neovim and do the
tasks directly in the file. Lines that start with  -->  are yours to edit.
Every lesson ends with a "CHECK YOURSELF" section.

If you get stuck anywhere, at any time:

    Esc Esc          get back to Normal mode (the safe place)
    u                undo the last change
    :q!  Enter       quit WITHOUT saving (nothing is lost but this session)

------------------------------------------------------------------------------
THE DAILY ROUTINE  (25 minutes, every day beats 3 hours on Sunday)
------------------------------------------------------------------------------

     5 min   Warm-up: redo the CHECK YOURSELF part of yesterday's lesson.
    15 min   Today's lesson, top to bottom.
     5 min   Use today's keys on something real (a config file, a commit
             message, a note). This is what makes it stick.

Rules that make the difference:

    1. No mouse and no arrow keys while practising. Ever.
    2. If you do something slowly twice, look up the fast way once.
    3. Do not customise anything before Day 27. Learn the defaults first.
    4. Say the command out loud: "delete inside word" = d i w.

------------------------------------------------------------------------------
THE PLAN
------------------------------------------------------------------------------

  WEEK 1  SURVIVAL                 You can open, edit, save and quit.
          Keep using VS Code for real work.
            Day 1   Modes, saving, quitting
            Day 2   Moving around
            Day 3   Getting into Insert mode the smart way
            Day 4   Delete, copy, paste, undo
            Day 5   Review challenge

  WEEK 2  THE VIM LANGUAGE         You edit with verb + target.
          Start doing small real edits in Neovim.
            Day 6   Operators and motions
            Day 7   Text objects
            Day 8   Jumping inside a line
            Day 9   Searching and the dot command
            Day 10  Visual mode + review

  WEEK 3  LAZYVIM AS YOUR IDE      Neovim becomes your default editor.
          VS Code is now only the fallback.
            Day 11  Finding files and switching buffers
            Day 12  The file explorer
            Day 13  Searching the whole project
            Day 14  Splits and the built-in terminal
            Day 15  Code intelligence (go to definition, rename, errors)

  WEEK 4  GIT + CLAUDE CODE        Your whole workflow lives in the terminal.
            Day 16  lazygit basics
            Day 17  Git changes inside the editor
            Day 18  Branches, stash, amend, undo
            Day 19  Neovim and Claude Code side by side
            Day 20  Review: ship a small feature end to end

  WEEK 5  SPEED                    You become faster than you were in VS Code.
            Day 21  Jumping anywhere
            Day 22  Code-aware editing
            Day 23  Registers and the clipboard
            Day 24  Search and replace
            Day 25  Macros

  WEEK 6  GRADUATION               You stop opening VS Code.
            Day 26  Project-wide replace and the quickfix list
            Day 27  Customising LazyVim
            Day 28  tmux: review, extra keys, your own config
            Day 29  Capstone project
            Day 30  Graduation checklist and what to learn next

tmux runs through the whole course: TMUX.txt gets you started, nine
"TMUX MINUTE" sections at the end of lessons add one or two keys each
(Days 2, 3, 5, 7, 9, 12, 14, 17, 22), Day 19 pairs Neovim with Claude Code,
and Day 28 is the review plus your own tmux config.

Weekends: no new lesson. Run  :Tutor  once (Neovim's built-in tutorial),
or redo the lesson that felt hardest.

------------------------------------------------------------------------------
FILES IN THIS FOLDER
------------------------------------------------------------------------------

    README.txt       this file
    TMUX.txt         tmux quick start: read once before Day 2
    practice         starts the UI / creates the daily drill (see below)
    drills/          one generated drill file per day
    PROGRESS.txt     checklist, tick a day off when you finish it
    CHEATSHEET.txt   every key from the course on one page
    week1 .. week6   the lessons
    playground/      a small Python project used from week 3 onward

------------------------------------------------------------------------------
REDOING A LESSON
------------------------------------------------------------------------------

This folder is a git repository, so the original lesson is always saved.
To reset one lesson to its untouched state, run this in a terminal:

    cd ~/nvim-practice
    git checkout lessons -- week1/day01-modes.txt

("lessons" is a git tag that always points at the original lesson text,
even after you start committing your own practice in week 4.)

The practice UI has a "Reset lesson" button that does the same.

------------------------------------------------------------------------------
THE PRACTICE UI AND DAILY DRILLS
------------------------------------------------------------------------------

    ./practice tmux      tmux workspace: next lesson left, shell right
    ./practice           open the next unfinished lesson in Neovim
    ./practice status    show how far you are

    ./practice ui        optional web UI, then open http://localhost:8765
                         Lessons, progress tracker, cheat sheet, drills.
                         It reads and writes PROGRESS.txt, so ticking a
                         day in Neovim or in the browser is the same thing.

    ./practice drill     create a NEW drill and open it in Neovim. Different
                         every time you run it, and it covers every lesson
                         you have ticked off in PROGRESS.txt.
    ./practice drill last   reopen the drill you were working on.

------------------------------------------------------------------------------
A NOTE ABOUT YOUR TERMINAL (Windows Terminal + WSL)
------------------------------------------------------------------------------

    * Ctrl-v is "paste" in Windows Terminal. Whenever a lesson says Ctrl-v,
      press Ctrl-q instead. It does the same thing in Neovim.
    * Lesson files underline "misspelled" words. That is the spell checker,
      it is harmless. Toggle it with  Space u s.
    * "Space" in the lessons means the space bar. It is your "leader" key:
      press it in Normal mode and wait, and a menu of commands appears.

vim: set nospell:
