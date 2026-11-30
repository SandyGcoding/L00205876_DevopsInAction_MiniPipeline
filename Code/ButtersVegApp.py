#ButtersVegApp

from openpyxl import load_workbook
from threading import Lock
import os
from flask_wtf.csrf import CSRFProtect
# Import a high-resolution timer to measure response times
from time import perf_counter

# Import Prometheus monitoring functions
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

#Create web application, display HTML Template, receive customer information entered
#g and Response added for Monitoring
from flask import Flask, render_template, request, g, Response 
app = Flask(__name__)
# Retrieve secret key from env variable not source code
app.config["SECRET_KEY"] = os.environ["BUTTERS_VEG_SECRET_KEY"]

# Prevent simultaneous stock updates
StockLock = Lock()

#TODO: Replace terminal input with Flask request.form when webpage is created
#action = input("\nWould you like to Buy or Sell vegetables? Enter Buy, Sell , Exit  >>>  ")

#Create Function for retrieval of stock in Veg.xlsx by Flask
def LoadStock():
    workbook = load_workbook ("Veg.xlsx")
    sheet = workbook.active
    
    vegetable = {}
      
    for veg, quantity in sheet.iter_rows(
        min_row=2, min_col=1, max_col=2, values_only=True
    ):
        if veg is not None:
            vegetable[veg] = quantity
            print(f"{veg}:{quantity}")

    workbook.close()
    return vegetable 

#Create seperate function for "Buy"
def BuyVeg(BVeg, BQuantity):  
    with StockLock:
        vegetable = LoadStock()    
        # Validate quantity before processing the order
        # TODO Add pop-up in HTML for user confirmation if Quantity entered > 30
        if not isinstance(BQuantity, int) or BQuantity <= 0:
            return "Please enter a valid positive whole number."
        
        # Retain server-side validation despite HTML dropdown restrictions
        if BVeg not in vegetable:
            return "This item is not listed."
        else:
            #Recheck stock in case another customer has made a purchase and system has not updated
            available = vegetable[BVeg]
            if BQuantity > available:
                return f"Only {available} available."
            else:
                #print(f"Thank you for purchasing {BQuantity} {BVeg}.")
                vegetable[BVeg] -= BQuantity
                #Deplete Stock quantity in Excel and save
                workbook = load_workbook("Veg.xlsx")
                sheet = workbook.active

                for row in range(2, sheet.max_row + 1):
                    if sheet.cell(row=row, column=1).value == BVeg:
                        sheet.cell(row=row, column=2).value = vegetable[BVeg]
                        break
                    
                workbook.save("Veg.xlsx")
                workbook.close()
                return f"Thank you for ordering {BQuantity} {BVeg}. \nPlease call us to arrange delivery"
  
#Create seperate function for "Sell"
def SellVeg(SVeg, SQuantity):
    # Validate and standardise vegetable name
    SVeg = SVeg.strip().title()

    if not SVeg or not SVeg.replace(" ", "").isalpha():
        return "Please enter a valid vegetable name."    
    with StockLock:
        vegetable = LoadStock()
        
        # Validate quantity before updating stock
        # TODO Add pop-up in HTML for user confirmation if Quantity entered > 30
        if not isinstance(SQuantity, int) or SQuantity <= 0:
            return "Please enter a valid positive whole number."


        # The HTML dropdown will include "Item not listed - Add new".
        # Selecting this option will display a text field for the vegetable name and a numeric field for the quantity.
        # Flask will pass these values to SellVeg().
        if SVeg not in vegetable:
            vegetable[SVeg] = SQuantity
            
            # Add new vegetable to Excel
            workbook = load_workbook("Veg.xlsx")
            sheet = workbook.active
            sheet.append([SVeg, SQuantity])
            workbook.save("Veg.xlsx")
            workbook.close()

            return f"Thank you. {SQuantity} {SVeg} added to stock. Please call us to arrange collection."
            
        else:
            # Increase stock quantity for an existing vegetable
            vegetable[SVeg] += SQuantity

            # Update existing vegetable quantity in Excel
            workbook = load_workbook("Veg.xlsx")
            sheet = workbook.active

            for row in range(2, sheet.max_row + 1):
                if sheet.cell(row=row, column=1).value == SVeg:
                    sheet.cell(row=row, column=2).value = vegetable[SVeg]
                    break

            workbook.save("Veg.xlsx")
            workbook.close()

            return f"Thank you. Stock quantity for {SVeg} has been updated to {vegetable[SVeg]}.\nPlease call us to arrange collection."


# Display website and process customer transactions
@app.route("/", methods=["GET", "POST"])
def Home():

    message = ""

    if request.method == "POST":

        Action = request.form.get("Action")
        Veg = request.form.get("Vegetable", "")

        # Convert quantity received from HTML to an integer
        try:
            Quantity = int(request.form.get("Quantity", ""))
        except ValueError:
            Quantity = 0

        # Process customer purchase
        if Action == "Buy":
            message = BuyVeg(Veg, Quantity)

        # Process customer sale
        elif Action == "Sell":

            if Veg == "__NEW__":
                Veg = request.form.get("NewVeg", "")

            message = SellVeg(Veg, Quantity)

        else:
            message = "Please select Buy or Sell."

    # Retrieve updated stock for display on website
    with StockLock:
        vegetable = LoadStock()

    return render_template(
        "ButtersVeg.html",
        vegetable=vegetable,
        message=message
    )

# Prometheus application monitoring

# Create a counter to record the total number of HTTP requests
# Categorise requests by HTTP method and response status
RequestCount = Counter(
    "butters_veg_http_requests_total",
    "Total HTTP requests",
    ["method", "status"]
)

# Create a histogram to measure application response times
RequestDuration = Histogram(
    "butters_veg_http_request_duration_seconds",
    "HTTP request duration in seconds"
)

# Record the start time before Flask processes each request
@app.before_request
def StartRequestTimer():
    g.RequestStart = perf_counter()

# Enable CSRF protection after initialising the request timer
csrf = CSRFProtect(app)

# Record monitoring metrics after Flask processes each request
@app.after_request
def RecordRequestMetrics(response):

    # Exclude Prometheus requests from website usage statistics
    if request.endpoint != "Metrics":

        # Increment the request counter by HTTP method and status
        RequestCount.labels(request.method, str(response.status_code)).inc()

        # Only record duration if the request timer was initialised
        if hasattr(g, "RequestStart"):
            RequestDuration.observe(perf_counter() - g.RequestStart)

    # Return the original response to the customer
    return response

# Create an endpoint for Prometheus to collect application metrics
@app.route("/metrics")
def Metrics():

    # Return the latest metrics in Prometheus-compatible format
    return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)

# Start Flask web application
if __name__ == "__main__":
    app.run()
