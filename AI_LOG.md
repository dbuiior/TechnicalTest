Answer : 

1) 5 Most usefull prompts
* Debugging and trouble shooting
Based on this project i found a part where we need to merge all of the data from the files, so i ask what is the best practices to merge / join files

* Data quality checking
The AI helps me check the quality of the data, for example the name_markehas values, and it helps me for better data understanding

* Evaluating the output
AI helps me check whether the output is allign with my assumption or not, and final checking all of the files.

* Making Formula
AI gives out that the formula for speciscenario , for example the ratio conversion, etc

* Explanation
AI also helps me understand the impact of code changes and the reasoning behind them. Rather than simply generating code. For example when i want to join the table, there also an attribute that align in both of files, so the files generate multiple same attribute for example cabang_x and cabang_y.


2) AI giving wrong answers
* The first mistakes happen when i want to join both of the table, where it suggest me to write code based on the raw data. Based on my assumption i want to  code based on the clean data

What do i do is searching for the pipeline flows that i have alraedy learn, and relay on best practices

* The second mistakes happen when i want to do the second task, where the autocomplete giving not as required as the task

What i do is debug the output from the file and then compare it to the question

3) Part of the code 
Part of the code that write by myself is :
Read the csv files
Full outer join
Making csv file as an output
Lowercasing the name_market
Aggregating and Grouping by to have a specific record
