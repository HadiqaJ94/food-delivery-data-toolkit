# Project: Parsing Deliveroo Emails for extracting data

**Members:** Hadiqa Javaid, Nicholas Dollet, Nayé Kanoute, Yu-Teng Cheng

**Extraction**

From deliveroo email reciepts extract important information like order information, restaurant information,
customer, order items, etc.

**Files**
deliveroo emails folder is the folder with all the webpages to be scraped. email_parsing_group_3.py is the python script and results.json contains the results scraped. 

**Installing libraries**

We begin by importing the libraries we need for this project. 
`requests` will download the web pages, `BeautifulSoup` will help us parse the HTML. 

**Normalizing messy text**
Defining a function that takes any string and returns a “cleaned” version of it. 

- (s or "")
Ensures that if s is None, it becomes an empty string instead of crashing.
- .replace("\xa0", " ")
Replaces non‑breaking spaces (\xa0) with normal spaces.
- .split()
Splits the string on any whitespace (multiple spaces, tabs, newlines).
- " ".join(...)
Rejoins everything with a single space.
This collapses messy spacing into clean spacing.
- .strip()
Removes leading and trailing spaces.

**Extracting Prices**
Defining a function that extracts the price of items on the page. The first step is using cleaning function defined above. If the string is empty, it returns nothing. Then we also define that if the price is in 0€ and is mentioned on the website as "free" it will return us 0 as price. The € is removed and replaced with a space and the , is replaced with . if the price is in float. Then using regex, we will not capture anything that is other than digits, a dot or a -symbol.

**Parsing order date and time**
We will now define a function that will take a date time from the html and return a date and a ISO time stamp. Looking at the html structure, the date time of the order is mentioned as "Tue_28_Jan_2020_12_45_01_.html". In order to defind the structure, we used regex to define that we are looking for a string that starts from "Mon/Tue..." then is separated by _ and then we define using regex the group to capture which is 2 digits, similary we define all the criteria using regex. Then, if this isn't maching, we will get nothing in our JSON export. Then we define the tuple group containing all items. Next, we mapped the month names abbreviated into numbers for each month. Finally we constructed a data time object.

**Extracting Order and other information**
We defined a function where using beautiful soup, we will read the html_path (the web page). We will be using the utf_8 encoding, which is the standard for the html. 
Then we defined different functions within this that will return us all the mentioned information in the structure we defind below. 

**Extracting order number**
We defined the extracting order number function which looks for the tag in html which contains this information. Then we will use regex to define the format fo the order number information, which is then added in the tuple. 

**Extracting restaurant information**
Then we defined the function to extract information about the restaurant. The p is the tag in html which contains the restaurant information. then within that, we defined a loop that will for the next p and the information within that looks like an address. Then it will return the information in the form of dictionary with the keys and the scrpaed text.

**Extracting customer information**
This function extracts customer information (name, address, city, postcode, phone number) from an HTML page where the customer block is formatted using "p class="alignleft" tags.The function identifies the first p that marks the start of this block, then walks down the next p tags to extract the rest. At the end, it returns the output in the form of a dictionary. 

**Extracting ordered items**
First a dictionary was set up to collect all information, then a loop that will look for every table row "tr" and inside all "p" tags of html using beautifulsoup. It extracts quantity, name and price. If each row has 3 p tags, It uses regex to match the text 1x, 10x, etc. to find quantity, then name as a string, and to get price it uses parse_price function. Then it appends all these things to the dictionary. 

**Extracting delievry and total inforamtion**
The defined function establishes that in each table row "tr" look for all "p" tabs and if there are 2 of the "p" tags then it looks for the text "frais de livraison" or "total" on the left and on the right it looks for the price using the price_parse function. 

**Scraping the folder with pages**
The finally we defined a scraping function that will read all the html pages stored in a folder. Then we define that the output must be extracted in a JSON file. Don't forget to change the path of the folder while running the code on your PC. 



