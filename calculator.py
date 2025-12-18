# Simple calculator with some intentional issues for AI review

def add(a, b):
    return a + b

def subtract(x, y):
    return x-y

def multiply(num1,num2):
    result = num1 * num2
    return result

def divide(a, b):
    # TODO: Add error handling
    return a / b

# Global variable (not ideal)
last_result = 0

def calculate(operation, a, b):
    if operation == "add":
        last_result = add(a, b)
    elif operation == "subtract":
        last_result = subtract(a, b)
    elif operation == "multiply":
        last_result = multiply(a, b)
    elif operation == "divide":
        last_result = divide(a, b)
    else:
        print("Unknown operation")
        return None
    
    return last_result

# Test without main guard
result = calculate("divide", 10, 0)
print(f"Result: {result}")
