import os
import csv
import math
import collections
recipesCSVFile = "recipes.csv"
def writeRecipesListCSVFile():
    if not os.path.exists(recipesCSVFile):
        data = [
            ["recipe_id", "title", "ingredients"],
            ["1", "Pizza", "flour, tomato, cheese, basil, salt, oil"],
            ["2", "Pasta", "pasta, oil, garlic, tomato, salt, parsley"],
            ["3", "Soup", "tomato, garlic, salt, basil"],
            ["4", "Garlic Bread", "bread, butter, garlic, parsley"],
            ["5", "Cheese Sandwich", "bread, cheese, butter"],
            ["6", "Vegetable Soup", "lettuce, tomato, garlic, salt,  basil"],
            ["7", "Cookie", "flour, sugar, oil, butter, milk, eggs, salt"],
            ["8", "Pancake", "flour, sugar, eggs, milk, oil, salt"],
            ["9", "Salad", "lettuce, tomato, cheese"],
            ["10", "Vegetable Sandwich", "bread, tomato, lettuce, cheese"]
        ]
        with open(recipesCSVFile, mode="w", newline="", encoding="utf-8") as f:
            writeRecipeList = csv.writer(f, quoting=csv.QUOTE_NONNUMERIC)
            writeRecipeList.writerows(data)
class BM25RecipeSearchEngine:
    def __init__(self, recipesCSVFilePath, algorithimKVariable=1.6, algorithimBVariable=0.8):
        self.algorithimKVariable = algorithimKVariable
        self.algorithimBVariable = algorithimBVariable   
        self.recipes = []
        self.recipeList = [] 
        self.recipeDocumentsLength = []
        self.recipesAverageDocumentsLength = 0
        self.documentFrequency = collections.Counter()
        self.inverseDocumentFrequency = {}
        self._load_data(recipesCSVFilePath)
        self._initialize_bm25()
    def _tokenize(self, recipesText):
        recipeIngredientTokens = []
        for item in recipesText.split(","):
            eachIngredientTokenComponent = item.lower().strip()
            recipeIngredientTokens.extend(eachIngredientTokenComponent.split())
        return recipeIngredientTokens
    def _load_data(self, recipesCSVFilePath):
        with open(recipesCSVFilePath, mode="r", encoding="utf-8") as f:
            readRecipesList = csv.DictReader(f)
            for individualRecipe in readRecipesList:
                self.recipes.append(individualRecipe)
                recipeIngredientTokens = self._tokenize(individualRecipe["ingredients"])
                self.recipeList.append(recipeIngredientTokens)
                self.recipeDocumentsLength.append(len(recipeIngredientTokens))
    def _initialize_bm25(self):
        numberOfDocuments = len(self.recipeList)
        self.recipesAverageDocumentsLength = sum(self.recipeDocumentsLength) / numberOfDocuments if numberOfDocuments > 0 else 0
        for eachDocument in self.recipeList:
            uniqueIngredientInRecipe = set(eachDocument)
            for ingredientsName in uniqueIngredientInRecipe:
                self.documentFrequency[ingredientsName] += 1
        for ingredientsName, frequency in self.documentFrequency.items():
            self.inverseDocumentFrequency[ingredientsName] = math.log((numberOfDocuments - frequency + 0.5) / (frequency + 0.5) + 1.0)
    def search(self, ingredientsInQuery, bestRecipeResults=3):
        ingredientsTokensInQuery = [recipeQuery.lower().strip() for recipeQuery in ingredientsInQuery.split() if recipeQuery.strip()]
        recipeScores = []
        for index, eachDocument in enumerate(self.recipeList):
            score = 0.0
            documentLength = self.recipeDocumentsLength[index]
            ingredientCount = collections.Counter(eachDocument)   
            for eachtoken in ingredientsTokensInQuery:
                if eachtoken in ingredientCount:
                    ingredientTermFrequency = ingredientCount[eachtoken]
                    inverseDocumentFrequencyRecipeValue = self.inverseDocumentFrequency.get(eachtoken, 0)                    
                    numerator = ingredientTermFrequency * (self.algorithimKVariable + 1)
                    denominator = ingredientTermFrequency + self.algorithimKVariable * (1 - self.algorithimBVariable + self.algorithimBVariable * (documentLength / self.recipesAverageDocumentsLength))                   
                    score += inverseDocumentFrequencyRecipeValue * (numerator / denominator)         
            recipeScores.append((score, self.recipes[index]))          
        recipeScores.sort(key=lambda x: x[0], reverse=True)
        return recipeScores[:bestRecipeResults]
def main():
    writeRecipesListCSVFile()
    recipeSearchStart = BM25RecipeSearchEngine(recipesCSVFile)
    print("\n" + "="*50)
    print("WELCOME TO THE RECIPE SEARCH APPLICATION")
    print("="*50)
    print("Write available ingredients to find recipes.")
    print("Write 'exit' to close the application.\n")
    while True:
        recipeInputList = input("Write available ingredients for the recipe: ").strip()
        if recipeInputList.lower() == 'exit':
            print("\n" + "="*50)
            print("RECIPE SEARCH APPLICATION EXIT")
            print("="*50)
            break
        if not recipeInputList:
            continue
        results = recipeSearchStart.search(recipeInputList)
        print(f"\nRecipes With Available Ingredients '{recipeInputList}':")
        print("-" * 70)
        recipeGenerated = False
        for score, recipe in results:
            if score > 0:
                print(f"Title: {recipe['title']} (Recipe Score: {score:.4f})")
                print(f"Ingredients: {recipe['ingredients']}")
                print("-" * 70)
                recipeGenerated = True
        if not recipeGenerated:
            print("There are no recipes generated. Write available ingredients")
            print("-" * 70)
        print()
if __name__ == "__main__":
    main()