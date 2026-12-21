from decimal import Decimal, getcontext
import copy;

getcontext().prec = 50


command = "start"
command = "end"

match command:
    case "start":
        print ("Starting ...")
    case "stop":
        print ("Stopping...")
    case "restart":
        print("Restarting ...")
    case _:
        print ("Unknown command...")

status_code = 404

match status_code:
    case 200:
        print("OK")
    case 301:
        print("Moved Permanently")
    case 404:
        print("resource Not found")
    case 500:
        print ("internal server error")
    case _:
        print ("unknown status")

status = 200

match status:
    case 200 | 201 | 202:
        print("Success")
    case 400 | 401 | 403 | 404 :
        print ("Client Error")
    case 500 | 502 | 503:
        print("Server error")
    case _:
        print ("Unknow status")

