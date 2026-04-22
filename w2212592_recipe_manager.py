import re
from datetime import datetime, time
import os


# VALIDATION HELPERS

def recordTime():
    """
    Prompts the user to enter a cooking time in HH:MM format.
    Validates that the time falls between 00:05 and 12:00.
    Keeps prompting until a valid time is entered.
    Returns the time as a formatted string.
    """
    while True:
        timeInput = input("Enter Time (HH:MM):")
        try:
            # Parse input string into a time object for comparison
            timeObject = datetime.strptime(timeInput, "%H:%M").time()

            # Define valid time boundaries
            lowerBound = time(0, 5)
            upperBound = time(12, 0)

            if (lowerBound <= timeObject <= upperBound):
                return timeObject.strftime("%H:%M")
            else:
                print("Please enter valid time between 00:05 and 12:00")

        except ValueError:
            print("Error please enter valid time")


def unitList():
    """
    Displays a numbered list of allowed measurement units.
    Prompts the user to select one by number.
    Keeps prompting until a valid selection is made.
    Returns the selected unit as a string.
    """
    ingUnits = ["g", "kg", "ml", "l", "cup", "tbsp", "tsp", "piece"]
    print("Select unit:")

    # Print each unit with a 1-based index
    for i, item in enumerate(ingUnits, start=0):
        print(f"{i + 1}.{item}")

    while True:
        try:
            ingUnit = int(input("Enter unit (select number):"))
            if (1 <= ingUnit <= len(ingUnits)):
                return ingUnits[ingUnit - 1]
            else:
                print("select valid number")
        except ValueError:
            print("Please select valid number from the list.")


def categoryList():
    """
    Prompts the user to select a recipe category from a predefined list.
    Input is case-insensitive. Keeps prompting until a valid category is entered.
    Returns the category in uppercase.
    """
    categories = ["BREAKFAST", "LUNCH", "DINNER", "DESSERT", "SNACK", "BEVERAGE"]

    while True:
        category = input(f"Select Category {categories} :").strip().lower()

        # Check input against lowercase versions of valid categories
        if (category in [c.lower() for c in categories]):
            return category.upper()
        else:
            print("Enter category from the list")


# DISPLAY FUNCTIONS

def displayRecipes(r):
    """
    Prints the full details of a single recipe dictionary.
    Displays ID, name, category, time, numbered ingredients, and tags.
    """
    print("\n========Recipe Found!=============\n")
    print(f"ID: {r['id']}")
    print(f"Name: {r['name']}")
    print(f"Category: {r['category']}")
    print(f"Time: {r['time']}")
    print("\nIngredients:")

    # Print each ingredient tuple as a numbered line
    for i, ing in enumerate(r["ingredients"], start=1):
        print(f" {i}. {ing[0]} - {ing[1]} {ing[2]}")

    # Show tags or fallback message if none exist
    print(f"\nTags: {','.join(r['tags']) if r['tags'] else 'No tags'}")


def viewAllRecipes(recipes):
    """
    Prints a summary list of all recipes showing ID, name, category, and time.
    Waits for the user to press Enter before returning to the main menu.
    """
    print("\n=================================")
    print("Total Recipes:", len(recipes))

    for r in recipes:
        print(f"{r['id']} | {r['name']} | {r['category']} | {r['time']}")

    input("\nPress 'Enter' to go back to main menu")


# FILE OPERATIONS

def saveFile(recipes, filename="w2212592_recipes.txt"):
    """
    Writes all recipes to a structured text file.
    Each recipe is written in a labelled block format that loadFile() can parse.
    Ingredients are stored as pipe-separated tuples.
    Overwrites the file on each save to reflect the current state.
    """
    try:
        with open(filename, "w") as f:
            for recipe in recipes:
                f.write("======RECIPE======\n")
                f.write(f"ID: {recipe['id']}\n")
                f.write(f"NAME: {recipe['name']}\n")
                f.write(f"CATEGORY: {recipe['category']}\n")
                f.write(f"TIME: {str(recipe['time'])}\n")
                f.write(f"TAGS: {','.join(recipe['tags'])}\n")

                # Serialise ingredient tuples to "name,qty,unit|name,qty,unit" format
                ingString = "|".join([",".join(map(str, ing)) for ing in recipe['ingredients']])
                f.write(f"INGREDIENTS: {ingString}\n")
                f.write("========END=======\n")

    except PermissionError:
        print("Error: Permission denied - cannot save file")
    except Exception as e:
        print(f"Error saving file: {e}")


def loadFile(filename="w2212592_recipes.txt"):
    """
    Reads and parses recipes from a structured text file.
    Reconstructs each recipe as a dictionary and adds it to a list.
    Validates that all required fields are present before accepting a recipe.
    Returns a list of recipe dictionaries.
    """
    recipes = []

    try:
        with open(filename, "r") as f:
            recipe = {}

            for line in f:
                line = line.strip()

                if (line == "======RECIPE======"):
                    # Start a fresh dictionary for each new recipe block
                    recipe = {}

                elif line.startswith("ID:"):
                    recipe["id"] = line.split(":", 1)[1].strip()

                elif line.startswith("NAME:"):
                    recipe["name"] = line.split(":", 1)[1].strip()

                elif line.startswith("CATEGORY:"):
                    recipe["category"] = line.split(":", 1)[1].strip()

                elif line.startswith("TIME:"):
                    recipe["time"] = line.split(":", 1)[1].strip()

                elif line.startswith("INGREDIENTS:"):
                    ingStr = line.split(":", 1)[1].strip()
                    ingredients = []

                    # Split pipe-separated ingredients and parse each tuple
                    for ing in ingStr.split("|"):
                        sections = ing.split(",")
                        if (len(sections) != 3):
                            print(f"Warning: Skipping malformed ingredient : '{ing}'")
                            continue
                        name, quant, unit = sections
                        try:
                            quant = float(quant)
                        except ValueError:
                            print(f"  Warning: Invalid quantity '{quant}' for '{name}', keeping as text.")
                        ingredients.append((name, quant, unit))

                    recipe["ingredients"] = ingredients

                elif line.startswith("TAGS"):
                    tagStr = line.split(":", 1)[1].strip()
                    # Reconstruct tags as a set; default to empty set if no tags saved
                    recipe['tags'] = set(tagStr.split(",")) if tagStr else set()

                elif line.startswith("========END======="):
                    # Only accept the recipe if all required fields were parsed
                    requiredKeys = ["id", "name", "category", "time", "ingredients", "tags"]
                    if all(k in recipe for k in requiredKeys):
                        recipes.append(recipe)
                    else:
                        print(f"Warning: Incomplete recipe block skipped (missing fields).")

        count = len(recipes)
        if (count == 0):
            print("File is empty contains no valid recipes")
        else:
            print(f"Loaded {count} recipes successfully!")

    except FileNotFoundError:
        print("No saved recipes found. Starting fresh.")
    except Exception as e:
        print(f"Error loading file {e}")

    return recipes


def exportRecipe(recipe):
    """
    Exports a single recipe to its own human-readable text file.
    Filename is derived from the recipe name with spaces replaced by underscores.
    """
    safeName = recipe['name'].replace(" ", "_")
    filename = f"recipe_{safeName}.txt"

    try:
        with open(filename, "w") as f:
            f.write(f"RECIPE :{recipe['name']}\n")
            f.write("===================================\n")
            f.write(f"Category :{recipe['category']}\n")
            f.write(f"Time :{recipe['time']}\n")
            f.write(f"INGREDIENTS:\n")
            for name, quant, unit in recipe["ingredients"]:
                f.write(f"-{name}: {quant} {unit}\n")
            f.write("===================================\n")

        print(f"\nRecipe exported successfully to {filename}")

    except Exception as e:
        print(f"\nError in exporting recipe: {e}")



# RECIPE OPERATIONS

def addRecipe(recipes):
    """
    Creates a new recipe using validated input from the Recipe class.
    Prompts the user for tags, builds the recipe dictionary,
    appends it to the list, and auto-saves after each addition.
    Loops until the user chooses to stop adding.
    """
    while True:
        recipe = Recipe()
        recipe.validate_recipe_input()

        tagsInput = input("Enter tags separated by commas (e.g. spicy, quick):").strip().lower()
        tags = set(t.strip() for t in tagsInput.split(",") if t.strip())

        # Auto-generate the next ID based on the highest existing ID number
        recipeDict = {
            "id": f"RCP{max((int(r['id'][3:]) for r in recipes), default=0) + 1:03}",
            "name": recipe.name,
            "ingredients": recipe.ingredients,
            "time": str(recipe.time),
            "category": recipe.category,
            "tags": tags
        }

        recipes.append(recipeDict)

        print("\nAuto-saving...")
        saveFile(recipes)
        print("\nSaved!\n")

        again = input("Do you want to add another recipe? (y/n): ").strip().lower()

        if again == "y":
            continue
        elif again == "n":
            break
        else:
            print("Enter y or n")


def showRecipeById(recipes):
    """
    Searches for a recipe by its ID and displays its full details.
    Uses a state flag to track whether a match was found.
    Loops until the user enters 'X' to exit.
    """
    while True:
        recipeId = input("Enter Recipe ID (enter X to leave):").strip().upper()

        if (recipeId == "X"):
            break

        found = False

        for r in recipes:
            if (recipeId == r["id"]):
                displayRecipes(r)
                found = True
                break

        if (not found):
            print("Recipe is not found")


def filterByCategory(recipes):
    """
    Counts how many recipes belong to a given category.
    Loops until the user enters 'X' to exit.
    """
    while True:
        category = input("\nEnter category(enter X to exit):").strip().upper()

        if (category == "X"):
            break

        # Count recipes matching the entered category
        count = 0
        for r in recipes:
            if (category == r["category"]):
                count += 1

        if count == 0:
            print("\nNo recipes in this category")
        else:
            print(f"\nFound {count} {category.upper()} recipes")


def ingSearch(recipes):
    """
    Searches for recipes containing all of the specified ingredients.
    Supports multi-ingredient search using comma-separated input.
    Partial name matching is used — 'egg' will match 'eggs'.
    Loops until the user enters 'x' to exit.
    """
    while True:
        print("\n Enter ingredients separated by commas (e.g. - flour, eggs) / 'x' to leave")
        search = input("\nEnter ingredient name:").strip().lower()

        if (search == "x"):
            break

        if (len(search) < 2):
            print("Please enter at least 2 characters")
            continue

        # Split input into individual search terms
        searchTerms = [term.strip() for term in search.split(",")]
        found = []

        for r in recipes:
            # Build a list of ingredient names for this recipe
            ingNames = [ing[0].lower() for ing in r["ingredients"]]
            allFound = True

            # Check that every search term appears in at least one ingredient name
            for term in searchTerms:
                matchFound = any(term in ingName for ingName in ingNames)
                if (not matchFound):
                    allFound = False
                    break

            if (allFound):
                found.append(r)

        if (not found):
            print(f"\nNo recipes found containing ALL of: {', '.join(searchTerms)}")
        else:
            for r in found:
                print(f" {r['id']} | {r['name']} | {r['category']}")


def getNumInput(prompt):
    """
    Generic helper that prompts for a non-negative integer input.
    Returns None if the user presses Enter without typing.
    Loops until valid input is provided.
    """
    while True:
        value = input(prompt).strip()

        if (value == ""):
            return None

        try:
            value = int(value)
            if (value < 0):
                print("Enter positive numbers")
                continue
            return value
        except ValueError:
            print("Enter a valid number")


def advancedFiltering(recipes):
    """
    Filters recipes based on a combination of category, time range, and ingredient count.
    All filters are optional — pressing Enter skips a filter.
    Uses AND logic: a recipe must match every active filter to appear in results.
    Loops until the user chooses to stop filtering.
    """
    while True:
        print("\n==========Advanced Filtering==========")
        print("Press 'Enter' to skip a filter\n")

        category = input("Enter category (BREAKFAST/LUNCH/DINNER/DESSERT/SNACK/BEVERAGE or blank to skip):").strip().upper()
        minTime = input("Enter minimum time in HH:MM(or blank to skip):").strip()
        maxTime = input("Enter maximum time in HH:MM(or blank to skip):").strip()
        minIng = input("Enter minimum count of ingredients (or blank to skip):")
        maxIng = input("Enter maximum count of ingredients (or blank to skip):")

        # Convert HH:MM strings to total minutes for comparison, or None if skipped
        minTime = (int(minTime.split(":")[0]) * 60 + int(minTime.split(":")[1])) if minTime != "" else None
        maxTime = (int(maxTime.split(":")[0]) * 60 + int(maxTime.split(":")[1])) if maxTime != "" else None
        minIng = int(minIng) if minIng != "" else None
        maxIng = int(maxIng) if maxIng != "" else None

        # Validate that min values don't exceed max values
        if (minTime is not None and maxTime is not None and minTime > maxTime):
            print("Minimum time cannot be greater than maximum time")
            continue
        if (minIng is not None and maxIng is not None and minIng > maxIng):
            print("Minimum ingredient cannot be greater than maximum ingredient")
            continue

        found = []

        for r in recipes:
            # Skip recipe if category filter is active and doesn't match
            if (category != "" and r['category'] != category):
                continue

            # Convert recipe time to minutes for range comparison
            parts = r["time"].split(":")
            mins = int(parts[0]) * 60 + int(parts[1])

            if (minTime is not None and mins < minTime):
                continue
            if (maxTime is not None and mins > maxTime):
                continue

            ingCount = len(r["ingredients"])
            if (minIng is not None and ingCount < minIng):
                continue
            if (maxIng is not None and ingCount > maxIng):
                continue

            found.append(r)

        print("\n==========Filter Results==========")
        if (not found):
            print("No recipes that matched your filter")
        else:
            print(f"Found {len(found)} recipe(s):\n")
            for r in found:
                parts = r["time"].split(":")
                mins = int(parts[0]) * 60 + int(parts[1])
                print(f" {r['id']} | {r['name']} | {r['category']} | {mins} mins | {len(r['ingredients'])} ingredients")

        again = input("\n Filter again? (y/n):").strip().lower()
        if (again != "y"):
            break


def editRecipe(recipes):
    """
    Allows the user to modify an existing recipe selected by ID.
    Presents a sub-menu to change name, ingredients, time, category, or tags.
    Changes are only saved to file when the user selects option 7.
    """
    while True:
        recipeId = input("Enter Recipe ID ('x' to exit):").strip().upper()

        if (recipeId == "X"):
            break

        found = False

        for recipe in recipes:
            if (recipeId == recipe["id"]):
                found = True
                break

        if (not found):
            print("Recipe not found")
            continue

        if (found):
            print("==========Current Recipe==========")
            displayRecipes(recipe)

            while True:
                print("\n==========Edit Options==========")
                print("1.Change Name")
                print("2.Add ingredient")
                print("3.Remove Ingredient")
                print("4.Update Time")
                print("5.Change Category")
                print("6.Edit Tags")
                print("7.Save")
                print("'x' to exit without saving")

                choice = input("Enter number:").strip()

                if (choice == "1"):
                    name = input("Name:").strip()
                    if (name.lower() == "x"):
                        continue
                    # Validate name meets length and alphabet requirements
                    if (not (3 <= len(name) <= 50) or not any(c.isalpha() for c in name)):
                        print("Invalid name. Must be 3-50 characters and contain a letter.")
                    else:
                        recipe["name"] = name

                elif (choice == "2"):
                    ingName = input("Enter ingredient Name:")
                    if (ingName.lower() == "x"):
                        continue
                    # Validate quantity is a positive number
                    while True:
                        try:
                            ingQuant = float(input("Enter quantity:"))
                            if (ingQuant <= 0):
                                print("Quantity must be greater than 0")
                                continue
                            break
                        except ValueError:
                            print("Please enter numeric value")
                    ingUnit = unitList()
                    recipe["ingredients"].append((ingName, ingQuant, ingUnit))

                elif (choice == "3"):
                    # Display numbered list of ingredients for the user to select from
                    for i, ing in enumerate(recipe["ingredients"], start=1):
                        print(f"{i}. {ing[0]} {ing[1]} {ing[2]}")

                    remove = input("Enter number to remove")

                    if (remove.lower() == "x"):
                        continue

                    remove = int(remove)

                    if 1 <= remove <= len(recipe["ingredients"]):
                        recipe["ingredients"].pop(remove - 1)
                        print("Ingredient removed")
                    else:
                        print("Invalid number")

                elif (choice == "4"):
                    recipe["time"] = recordTime()

                elif (choice == "5"):
                    recipe["category"] = categoryList()

                elif (choice == "6"):
                    tagsInput = input("Enter new tags (comma separated):").strip().lower()
                    recipe['tags'] = set(t.strip() for t in tagsInput.split(",") if t.strip())

                elif (choice == "7"):
                    saveFile(recipes)
                    print(f"Recipe {recipe['id']} updated successfully")
                    break

                elif (choice == "x"):
                    print("Exiting without saving")
                    break


def deleteRecipe(recipes):
    """
    Deletes a recipe from the list after displaying it and confirming with the user.
    Saves the updated list to file immediately after deletion.
    Loops until the user enters 'X' to exit.
    """
    while True:
        recipeId = input("Enter recipe ID ('x' to exit):").strip().upper()

        if (recipeId == "X"):
            break

        found = False

        for recipe in recipes:
            if (recipeId == recipe["id"]):
                found = True
                break

        if (not found):
            print("Recipe doesn't exist")
            continue

        if (found):
            displayRecipes(recipe)
            confirm = input("Are you sure you want to delete? (y/n):")

            if (confirm == "y"):
                recipes.remove(recipe)
                saveFile(recipes)
                print(f"Recipe {recipeId} Deleted successfully!")
            elif (confirm == "n"):
                print("Deletion cancelled")
                continue
            else:
                print("Enter valid input!")


def duplicateRecipe(recipes):
    """
    Creates a copy of an existing recipe with a new ID and user-specified name.
    All other fields (ingredients, time, category, tags) are copied from the original.
    Saves automatically after duplication.
    """
    while True:
        recipeId = input("Enter recipe ID ('x' to exit):").strip().upper()

        if (recipeId == "X"):
            break

        found = False

        for recipe in recipes:
            if (recipeId == recipe["id"]):
                found = True
                break

        if (not found):
            print("Recipe doesn't exist")

        if (found):
            displayRecipes(recipe)
            newName = input("Enter name for the duplicate:")

            newRecipe = {
                "id": f"RCP{max((int(r['id'][3:]) for r in recipes), default=0) + 1:03}",
                "name": newName,
                "ingredients": list(recipe['ingredients']),  # shallow copy of ingredient list
                "time": recipe['time'],
                "category": recipe['category'],
                "tags": set(recipe['tags'])  # copy tags into a new set
            }

            recipes.append(newRecipe)
            saveFile(recipes)
            print(f"Recipe duplicated successfully as {newRecipe['id']}")

            again = input("Duplicate another recipe? (y/n):")
            if (again != "y"):
                break


def recipeSummary(recipes):
    """
    Displays a statistical summary of the entire recipe book.
    Includes: total count, breakdown by category, cooking time distribution,
    top 3 most used ingredients, and average/largest/smallest recipe by ingredient count.
    """
    if (not recipes):
        print("No recipes loaded")
        return

    print("\n========================================")
    print("\nRECIPE BOOK SUMMARY")
    print("\n========================================")
    print(f"Total recipes: {len(recipes)}")

    # Count recipes per category
    categories = ["BREAKFAST", "LUNCH", "DINNER", "DESSERT", "SNACK", "BEVERAGE"]
    print("\nRecipe by category:")
    for cat in categories:
        count = sum(1 for r in recipes if r['category'] == cat)
        print(f" {cat} : {count}")

    # Categorise recipes into quick, medium, and long by cooking time
    quick = medium = long = 0
    for r in recipes:
        parts = r['time'].split(':')
        mins = int(parts[0]) * 60 + int(parts[1])

        if (mins < 30):
            quick += 1
        elif (mins <= 60):
            medium += 1
        else:
            long += 1

    print(f"\nCooking Time Distribution:")
    print(f"Quick (<30 min): {quick} recipes")
    print(f"Medium (30-60 min): {medium} recipes")
    print(f"Long (>60 min): {long} recipes")

    # Count how many recipes each ingredient appears in
    ingCount = {}
    for r in recipes:
        for ing in r['ingredients']:
            name = ing[0].lower()
            if name not in ingCount:
                ingCount[name] = 0
            ingCount[name] += 1

    # Sort ingredients by frequency and display top 3
    sortedIng = sorted(ingCount.items(), key=lambda x: x[1], reverse=True)
    print("\nMost ingredients used:")
    for i, (name, count) in enumerate(sortedIng[:3], start=1):
        print(f"{i}. {name.capitalize()} - appears in {count} recipes")

    # Calculate average, largest, and smallest by ingredient count
    ingCounts = [len(r['ingredients']) for r in recipes]
    avg = sum(ingCounts) / len(recipes)
    largest = max(recipes, key=lambda r: len(r['ingredients']))
    smallest = min(recipes, key=lambda r: len(r['ingredients']))

    print(f"\nAverage ingredients per recipe: {avg:.1f}")
    print(f"Largest Recipe: {largest['id']} with {len(largest['ingredients'])} ingredients")
    print(f"Smallest Recipe: {smallest['id']} with {len(smallest['ingredients'])} ingredients")
    print("\n========================================")


# RECIPE CLASS

class Recipe:
    """
    Represents a single recipe with name, ingredients, time, and category.
    Handles all input validation through validate_recipe_input().
    """

    def __init__(self, name=None, ingredients=None, time=None, category=None):
        """
        Initialises recipe attributes.
        Ingredients defaults to an empty list to avoid mutable default argument issues.
        """
        self.name = name
        self.ingredients = ingredients if ingredients is not None else []
        self.time = time
        self.category = category

    def add_ingredient(self, ingName, ingQuant, ingUnits):
        """
        Adds an ingredient tuple to the recipe.
        If the same ingredient name and unit already exists, prompts the user
        to confirm before adding the duplicate.
        """
        for ing in self.ingredients:
            if (ing[0].lower() == ingName.lower() and ing[2] == ingUnits):
                selection = input(f"Ingredient {ingName} duplicated, do you want to add? (y/n):")
                if (selection != "y"):
                    return

        self.ingredients.append((ingName, ingQuant, ingUnits))

    def validate_recipe_input(self):
        """
        Collects and validates all recipe fields from user input.
        Enforces rules for name, ingredients, time, and category.
        Prints a summary upon successful validation.
        """

        # Name validation
        while True:
            self.name = input("\nEnter Name:").strip()

            if not (self.name.strip()):
                print("Name cannot be left empty")
                continue

            if not (3 <= len(self.name) <= 50):
                print("Name should have 3 to 50 characters")
                continue

            if not any(char.isalpha() for char in self.name):
                print("Name should contain at least one alphabet character")
                continue

            # Only allow letters, spaces, hyphens, and apostrophes
            if not re.match(r"^[a-zA-Z\s'-]+$", self.name):
                print("Name shouldn't have special characters")
                continue

            break

        print("\nEnter ingredients :")
        while True:
            ingName = input("\nEnter name (enter 's' to save and exit):").strip().lower()

            if (ingName == "s"):
                if (len(self.ingredients) < 3):
                    print("Please enter at least 3 ingredients")
                    continue
                break

            # Stop collecting if the maximum is reached
            if (len(self.ingredients) >= 20):
                print("Maximum 20 ingredients reached, saving automatically")
                break

            if not (3 <= len(ingName) <= 30):
                print("Name should have 3 to 30 characters")
                continue

            # Quantity must be a positive number
            while True:
                try:
                    ingQuant = float(input("Enter quantity:"))
                    if (ingQuant <= 0):
                        print("Quantity must be greater than zero")
                        continue
                    break
                except ValueError:
                    print("Please enter numeric value")

            ingUnits = unitList()
            self.add_ingredient(ingName, ingQuant, ingUnits)

        self.time = recordTime()
        self.category = categoryList()

        print("\n----------- Recipe Validated Successfully! -----------")
        print("Name:", self.name)
        print("Ingredients:", len(self.ingredients))
        print("Time:", self.time)
        print("Category:", self.category)


def mainMenu(recipes):
    """
    Displays the main menu and routes user input to the appropriate function.
    Loops continuously until the program is closed.
    """
    while True:
        print("\n--------Recipe Manager---------\n")
        print("1. Add new recipe")
        print("2. View All Recipes")
        print("3. View Recipe by ID")
        print("4. Count recipes per category")
        print("5. Load file")
        print("6. Search by ingredient")
        print("7. Advance Filtering")
        print("8. Edit recipes")
        print("9. Delete recipes")
        print("10. Duplicate recipes")
        print("11. Recipe Summary")
        print("12. Save Recipes")
        print("13. Export Recipes")
        print("14. Exit")

        choice = input("\nChoose an option (1-14):").strip()

        if (choice == "1"):
            addRecipe(recipes)
        elif (choice == "2"):
            viewAllRecipes(recipes)
        elif (choice == "3"):
            showRecipeById(recipes)
        elif (choice == "4"):
            filterByCategory(recipes)
        elif (choice == "5"):
            # Replace current recipe list with freshly loaded data
            loaded = loadFile()
            recipes.clear()
            recipes.extend(loaded)
        elif (choice == "6"):
            ingSearch(recipes)
        elif (choice == "7"):
            advancedFiltering(recipes)
        elif (choice == "8"):
            editRecipe(recipes)
        elif (choice == "9"):
            deleteRecipe(recipes)
        elif (choice == "10"):
            duplicateRecipe(recipes)
        elif (choice == "11"):
            recipeSummary(recipes)
        elif (choice == "12"):
            try:
                saveFile(recipes)
                print("Recipes saved successfully to recipes.txt")
            except Exception as e:
                print(f"Error in saving file: {e}")
        elif (choice == "13"):
            # Search by name and export the matching recipe
            while True:
                search = input("\nEnter recipe name ('x' to exit):").strip()
                if (search.lower() == "x"):
                    break

                found = False
                for recipe in recipes:
                    if (search.lower() == recipe["name"].lower()):
                        exportRecipe(recipe)
                        found = True
                        break

                if (not found):
                    print("Name doesn't exist")
        elif(choice == "14"):
            print("Goodbye!")
            break
        
        else:
            print("Enter valid input")


def main():
    """
    Entry point for the program.
    Loads existing recipes from file if available, otherwise starts fresh.
    """
    print("========================================")
    print("   Welcome to the Recipe Manager!")
    print("========================================")
    
    if os.path.exists("w2212592_recipes.txt"):
        recipes = loadFile("w2212592_recipes.txt")
    else:
        recipes = []

    mainMenu(recipes)


main()