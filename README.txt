========================================
Recipe Manager - README
========================================

HOW TO RUN
----------
1. Make sure Python is installed on your computer
2. Place the program file and your StudentUOWID_recipes.txt 
   file in the same folder
3. Open a terminal in that folder
4. Run the command: python recipe_manager.py

PYTHON VERSION
--------------
Python 3.x (developed and tested on Python 3.10+)
No external libraries required — only built-in modules
(re, datetime, os) are used.

SPECIAL INSTRUCTIONS
--------------------
- The program will automatically load StudentUOWID_recipes.txt
  on startup if it exists in the same folder
- If no file is found, the program starts with an empty 
  recipe list
- Recipes are auto-saved after every add, edit, delete, 
  and duplicate operation
- To exit the ingredient entry screen type 's' to save 
  or add at least 3 ingredients first

IMPLEMENTED FEATURES
--------------------
1.  Add new recipe with full input validation
2.  View all recipes (summary list)
3.  View single recipe by ID
4.  Filter and count recipes by category
5.  Load recipes from file
6.  Search recipes by ingredient (supports multi-ingredient
    AND search)
7.  Advanced filtering (category + time range + 
    ingredient count combined)
8.  Edit existing recipe (name, ingredients, time, 
    category, tags)
9.  Delete recipe with confirmation
10. Duplicate recipe with new name
11. Recipe book summary and statistics
12. Manual save to file
13. Export single recipe to separate text file
14. Exit program

========================================

AI ASSISTANCE DECLARATION
--------------------------
AI tools were used in the following limited ways:
- Code review: AI was used to identify and explain bugs
  (e.g. logic errors, incorrect validation ranges). 
  All fixes were implemented and understood by me.
- Comments: AI was used to improve comment style and 
  add docstrings to existing functions. The code and 
  logic is entirely my own work.