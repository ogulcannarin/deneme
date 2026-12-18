# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `recipe_model_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts2d7901859f03).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 51 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestParseIngredient > a decimal quantity such as 1.5 gives Qty 1.5 | passed |
| TestParseIngredient > a first word that is not a number, such as few, gives ErrParse | passed |
| TestParseIngredient > a fraction quantity written with a slash gives its value | passed |
| TestParseIngredient > a fraction with zero denominator gives ErrParse | passed |
| TestParseIngredient > a line with a quantity and no name gives ErrParse | passed |
| TestParseIngredient > a line with a unit but no name gives ErrParse | passed |
| TestParseIngredient > a mixed number of a whole number and a fraction gives their sum | passed |
| TestParseIngredient > a negative quantity gives ErrParse | passed |
| TestParseIngredient > a quantity of 0 gives ErrParse | passed |
| TestParseIngredient > a quantity of 0.01 is accepted as greater than 0 | passed |
| TestParseIngredient > a second number that is not a fraction gives ErrParse | passed |
| TestParseIngredient > a word after the quantity that is not a known unit is part of the name and Unit is empty | passed |
| TestParseIngredient > an empty line gives ErrParse | passed |
| TestParseIngredient > an integer quantity gives Qty and the rest of the line is the name | passed |
| TestParseIngredient > each known unit g kg ml l tsp tbsp cup is recognised as unit | passed |
| TestParseIngredient > the name words are joined with one space and stored in lowercase | passed |
| TestParseIngredient > the unit is matched case-insensitively and stored in lowercase | passed |
| TestParseRecipe > a first line without # gives ErrParse | passed |
| TestParseRecipe > a missing serves line gives ErrParse | passed |
| TestParseRecipe > a serves value that is not a positive integer gives ErrParse | passed |
| TestParseRecipe > a title line and a serves line give Name and Servings and the other lines are ingredients | passed |
| TestParseRecipe > an ingredient line that ParseIngredient rejects gives ErrParse | passed |
| TestParseRecipe > empty lines are ignored | passed |
| TestParseRecipe > empty text gives ErrParse | passed |
| TestParseRecipe > serves 1 is accepted as a positive integer | passed |
| TestScale > negative servings give ErrServings | passed |
| TestScale > scaling to fewer servings halves the quantities | passed |
| TestScale > scaling to more servings multiplies quantities by servings over Servings and sets Servings | passed |
| TestScale > servings 0 gives ErrServings | passed |
| TestScale > servings 1 is accepted | passed |
| TestScale > the input recipe and its Items are not modified | passed |
| TestShoppingList > a count total of 1.5 is written as 1.5 without trailing zeros | passed |
| TestShoppingList > a mass total of 999 g is written in grams | passed |
| TestShoppingList > a mass total of exactly 1000 g is written as 1 kg | passed |
| TestShoppingList > a total is rounded to two decimals and trailing zeros are not written | passed |
| TestShoppingList > a volume total of 999 ml is written in millilitres | passed |
| TestShoppingList > a volume total of exactly 1000 ml is written as 1 l | passed |
| TestShoppingList > for one name mass comes before volume before count | passed |
| TestShoppingList > lines are ordered alphabetically by name | passed |
| TestShoppingList > mass from several recipes is summed and kg written with two decimals | passed |
| TestShoppingList > the same ingredient in two recipes is summed | passed |
| TestShoppingList > the threshold compares the raw total so 999.996 g gives 1000 g | passed |
| TestShoppingList > volumes given in different units are converted to millilitres before summing | passed |
| TestToBase > an item without unit keeps its quantity with dimension count | passed |
| TestToBase > cup is converted with 240 millilitres per unit | passed |
| TestToBase > g is kept as grams with dimension mass | passed |
| TestToBase > kg is converted to grams with dimension mass | passed |
| TestToBase > l is converted to millilitres with dimension volume | passed |
| TestToBase > ml is kept as millilitres with dimension volume | passed |
| TestToBase > tbsp is converted with 15 millilitres per unit | passed |
| TestToBase > tsp is converted with 5 millilitres per unit | passed |
