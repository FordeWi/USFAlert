import sys

def user_input():
    sys.stderr.write("Enter Two-Step Verification Code: ")
    code_input = input()
    return code_input

if __name__ == "__main__":
    sys.stdout.write(user_input())