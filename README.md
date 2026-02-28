# Jefezone Requirements #  

Jeferzone is an artists website which has galleries of original art, screen prints and monoprints.

The core requirements of the website are as follows;  
- The app should provide galleries for three projects. Each gallery contains between 9 - 18 pictures. (2 pages of nine)
- Galleries will have original art, screen prints, monoprints, signed giclee prints
- Items listed in a gallery are available for sale, and there will be a means to purchase an artwork or print by selecting it and adding it a shopping basket.
- Some artworks have variants, eg a giclee print can be regular size or large. Large being twice as big and twice as expensive

- The app should have a Merch page where users can buy merchandise such as branded T-Shirts, Hoodies, Mugs, Phone Cases etc
- Merch can also have variants, eg T-Shirts (s/m/l), (ladies, gents) etc

- The app should have a contact page, allowing anyone to send a message to make enquiries. This is stored in the app and forwarded to the jeferzone enquiries email account

- When a user choses an merch item or an artwork it is added to their shopping basket.
- The App is connected to Royal Mail and Postage is calculated using their API, postage depends on class of mail, weight, size, country
- Price and Postage is calculated at checkout.
- The App is connected to Stripe and payments can be made using the Stripe API

**Future Expansion**
- Print on demand and digital downloads.
- Blog section where blogs posts are made on current projects, exhibitions and events
- Search feature which returns list of artworks or blog posts using a keyword search

## Core Business Domains ##  

🎨 **1. Artwork Domain**  
*Represents artistic works.*  
- Galleries
- Artworks
- Editions / print types
- Artwork variants

🛍 **2. Commerce Domain**  
*Selling things.*  
- Products
- Variants
- Basket
- Orders
- Order items

🚚 **3. Fulfilment Domain**  
*Shipping & delivery.*  
- Shipping classes
- Weight
- Destination
- Royal Mail calculation

💳 **4. Payment Domain**  
*Stripe interaction.*  
- Payment intent
- Payment status
- Transaction reference

📬 **5. Communication Domain**  
- Contact messages.
- Blog/Events Calander  
- About Jeferzone page

## Initial Process Flow ##  
**Opening a galery and seeing artworks**  

The first thing they may do is open a gallery which will display a page of images for that project. Clicking on an image will load a page where they can get a more detailed view of the artwork and read some descriptive text about it. It has a price, dimensions etc.

There are two places where the user can choose items to buy. The Gallery and the Merch Store. Lets look at the gallery first

**Adding an artwork to the Shopping Cart**
The user clicks on an artwork and a page is displayed featuring that artwork. Hovering over the image displays magnification image which links to a hi-res image amd show fine detail so that a customer can get a better idea of what they're buying. Other details are displayed such as description, image dimensions as well as scope for including supplementary video and audio where appropriate.  

The option to choose to buy the original (Product)  
- the original (original canvas, screen print, monoprint, etching or whatever it is)

The option to choose to buy artwork variations.  
- regular digital print (300gsm card, 29cm x 42)
- digital download (hi-res pdf, 29cm x 42cm)
- regular giclee print (300gsm archivale watercolor paper, 29cm x 42cm ) 
- large giclee (300gsm archival watercolor paper, 42cm x 60cm)  

the user can select any number of variations and for each variation can choose any quantity. eg he can choose to select the original, five regular digital prints, two large giclee or any combination he wants. 

There is an "Add To Cart" button and when this is clicked his choices are added to the shopping cart and the cart shows the number of items in the cart.


