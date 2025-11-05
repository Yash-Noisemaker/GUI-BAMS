import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime

# Your existing Transaction, BankAccount, and Bank classes remain exactly the same
class Transaction:
    def __init__(self, transaction_type, amount, balance_after):
        self.type = transaction_type
        self.amount = amount
        self.timestamp = datetime.now()
        self.balance_after = balance_after

    def __str__(self):
        return f"{self.timestamp.strftime('%Y-%m-%d %H:%M')} | {self.type:10} | ${self.amount:9.2f} | Balance: ${self.balance_after:.2f}"

class BankAccount:
    def __init__(self, account_number, account_holder, pin, initial_deposit=0):
        self.account_number = account_number
        self.account_holder = account_holder
        self.__balance = initial_deposit
        self.__pin = pin
        self.transaction_history = []
        
        if initial_deposit > 0:
            self.transaction_history.append(Transaction("Deposit", initial_deposit, self.__balance))

    def check_pin(self, pin_attempt):
        return self.__pin == pin_attempt

    def get_balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            new_transaction = Transaction("Deposit", amount, self.__balance)
            self.transaction_history.append(new_transaction)
            return True
        return False

    def withdraw(self, amount, pin_attempt):
        if not self.check_pin(pin_attempt):
            return False, "Error: Incorrect PIN."
        if amount <= 0:
            return False, "Error: Amount must be positive."
        if amount > self.__balance:
            return False, "Error: Insufficient funds."

        self.__balance -= amount
        new_transaction = Transaction("Withdrawal", amount, self.__balance)
        self.transaction_history.append(new_transaction)
        return True, "Withdrawal successful."

    def display_transaction_history(self):
        history = f"\nTransaction History for {self.account_holder} ({self.account_number}):\n"
        history += "-" * 65 + "\n"
        for transaction in self.transaction_history:
            history += str(transaction) + "\n"
        history += "-" * 65
        return history

class Bank:
    def __init__(self):
        self.__accounts = {}
        self.__total_accounts = 0

    def __generate_account_number(self):
        self.__total_accounts += 1
        return str(1000 + self.__total_accounts)

    def create_account(self, account_holder, pin, initial_deposit=0):
        new_account_num = self.__generate_account_number()
        new_account = BankAccount(new_account_num, account_holder, pin, initial_deposit)
        self.__accounts[new_account_num] = new_account
        return new_account_num

    def __authenticate(self, account_number, pin):
        account = self.__accounts.get(account_number)
        if account and account.check_pin(pin):
            return account
        return None

    def deposit(self, account_number, amount):
        account = self.__accounts.get(account_number)
        if account:
            if account.deposit(amount):
                return True, f"Deposited ${amount:.2f} successfully."
            else:
                return False, "Deposit failed. Amount must be positive."
        return False, "Account not found."

    def withdraw(self, account_number, amount, pin):
        account = self.__authenticate(account_number, pin)
        if account:
            success, message = account.withdraw(amount, pin)
            return success, message
        return False, "Authentication failed. Check account number and PIN."

    def check_balance(self, account_number, pin):
        account = self.__authenticate(account_number, pin)
        if account:
            balance = account.get_balance()
            return True, f"Your current balance is: ${balance:.2f}"
        return False, "Authentication failed. Check account number and PIN."

    def show_history(self, account_number, pin):
        account = self.__authenticate(account_number, pin)
        if account:
            history = account.display_transaction_history()
            return True, history
        return False, "Authentication failed. Check account number and PIN."

# Tkinter GUI Application
class BankGUI:
    def __init__(self):
        self.bank = Bank()
        self.current_account = None
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Hell Bank - Banking System")
        self.root.geometry("600x500")
        self.root.configure(bg='#f0f0f0')
        
        # Apply a modern theme
        self.style = ttk.Style()
        self.style.configure('TFrame', background='#f0f0f0')
        self.style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'))
        
        self.create_main_screen()
        
    def create_main_screen(self):
        """Create the main welcome screen"""
        self.clear_screen()
        
        # Header
        header_frame = ttk.Frame(self.root)
        header_frame.pack(pady=20)
        
        ttk.Label(header_frame, text="🏦 Hell Bank", style='Header.TLabel').pack()
        ttk.Label(header_frame, text="Insecure Banking System").pack(pady=5)
        ttk.Label(header_frame, text="========================================================").pack(pady=20)
        # Main buttons frame
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=30)
        
        ttk.Button(button_frame, text="Create New Account", 
                  command=self.create_account_screen, width=25).pack(pady=10)
        ttk.Button(button_frame, text="Login to Existing Account", 
                  command=self.login_screen, width=25).pack(pady=10)
        ttk.Button(button_frame, text="Exit", 
                  command=self.root.quit, width=25).pack(pady=10)
    
    def create_account_screen(self):
        """Screen for creating new accounts"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Create New Account", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        # Name entry
        ttk.Label(form_frame, text="Account Holder Name:").grid(row=0, column=0, sticky='w', pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.grid(row=0, column=1, pady=5, padx=10)
        
        # PIN entry
        ttk.Label(form_frame, text="4-digit PIN:").grid(row=1, column=0, sticky='w', pady=5)
        pin_entry = ttk.Entry(form_frame, show="*", width=30)
        pin_entry.grid(row=1, column=1, pady=5, padx=10)
        
        # Initial deposit
        ttk.Label(form_frame, text="Initial Deposit ($):").grid(row=2, column=0, sticky='w', pady=5)
        deposit_entry = ttk.Entry(form_frame, width=30)
        deposit_entry.grid(row=2, column=1, pady=5, padx=10)
        
        def create_account():
            name = name_entry.get()
            pin = pin_entry.get()
            deposit = deposit_entry.get()
            
            if not name or not pin or not deposit:
                messagebox.showerror("Error", "All fields are required!")
                return
                
            if not pin.isdigit() or len(pin) != 4:
                messagebox.showerror("Error", "PIN must be 4 digits!")
                return
                
            try:
                deposit_amount = float(deposit)
                if deposit_amount < 0:
                    messagebox.showerror("Error", "Deposit must be positive!")
                    return
                    
                account_num = self.bank.create_account(name, pin, deposit_amount)
                messagebox.showinfo("Success", 
                                  f"Account created successfully!\n"
                                  f"Account Number: {account_num}\n"
                                  f"Holder Name: {name}\n"
                                  f"Initial Deposit: ${deposit_amount:.2f}")
                self.create_main_screen()
                
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid deposit amount!")
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Create Account", 
                  command=create_account).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Main", 
                  command=self.create_main_screen).pack(side='left', padx=10)
    
    def login_screen(self):
        """Screen for logging into existing accounts"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Login to Your Account", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Account Number:").grid(row=0, column=0, sticky='w', pady=5)
        acc_entry = ttk.Entry(form_frame, width=30)
        acc_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(form_frame, text="PIN:").grid(row=1, column=0, sticky='w', pady=5)
        pin_entry = ttk.Entry(form_frame, show="*", width=30)
        pin_entry.grid(row=1, column=1, pady=5, padx=10)
        
        def login():
            acc_num = acc_entry.get()
            pin = pin_entry.get()
            
            account = self.bank._Bank__authenticate(acc_num, pin)
            if account:
                self.current_account = account
                self.account_operations_screen()
            else:
                messagebox.showerror("Error", "Invalid account number or PIN!")
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Login", command=login).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Main", 
                  command=self.create_main_screen).pack(side='left', padx=10)
    
    def account_operations_screen(self):
        """Main operations screen after login"""
        self.clear_screen()
        
        # Welcome header
        welcome_text = f"Welcome, {self.current_account.account_holder}!"
        ttk.Label(self.root, text=welcome_text, style='Header.TLabel').pack(pady=20)
        
        ttk.Label(self.root, text=f"Account: {self.current_account.account_number}").pack()
        
        # Operations buttons
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=30)
        
        ttk.Button(button_frame, text="Deposit Money", 
                  command=self.deposit_screen, width=20).grid(row=0, column=0, pady=10, padx=10)
        ttk.Button(button_frame, text="Withdraw Money", 
                  command=self.withdraw_screen, width=20).grid(row=0, column=1, pady=10, padx=10)
        ttk.Button(button_frame, text="Check Balance", 
                  command=self.check_balance_screen, width=20).grid(row=1, column=0, pady=10, padx=10)
        ttk.Button(button_frame, text="Transaction History", 
                  command=self.transaction_history_screen, width=20).grid(row=1, column=1, pady=10, padx=10)
        
        # Bottom buttons
        bottom_frame = ttk.Frame(self.root)
        bottom_frame.pack(pady=20)
        
        ttk.Button(bottom_frame, text="Logout", 
                  command=self.create_main_screen).pack(side='left', padx=10)
        ttk.Button(bottom_frame, text="Exit System", 
                  command=self.root.quit).pack(side='left', padx=10)
    
    def deposit_screen(self):
        """Screen for depositing money"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Deposit Money", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Amount to Deposit ($):").grid(row=0, column=0, pady=10)
        amount_entry = ttk.Entry(form_frame, width=20)
        amount_entry.grid(row=0, column=1, pady=10, padx=10)
        
        def process_deposit():
            amount = amount_entry.get()
            try:
                amount_float = float(amount)
                success, message = self.bank.deposit(self.current_account.account_number, amount_float)
                if success:
                    messagebox.showinfo("Success", message)
                    self.account_operations_screen()
                else:
                    messagebox.showerror("Error", message)
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount!")
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Deposit", 
                  command=process_deposit).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Operations", 
                  command=self.account_operations_screen).pack(side='left', padx=10)
    
    def withdraw_screen(self):
        """Screen for withdrawing money"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Withdraw Money", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="PIN:").grid(row=0, column=0, pady=5)
        pin_entry = ttk.Entry(form_frame, show="*", width=20)
        pin_entry.grid(row=0, column=1, pady=5, padx=10)
        
        ttk.Label(form_frame, text="Amount to Withdraw ($):").grid(row=1, column=0, pady=5)
        amount_entry = ttk.Entry(form_frame, width=20)
        amount_entry.grid(row=1, column=1, pady=5, padx=10)
        
        def process_withdraw():
            pin = pin_entry.get()
            amount = amount_entry.get()
            try:
                amount_float = float(amount)
                success, message = self.bank.withdraw(self.current_account.account_number, amount_float, pin)
                if success:
                    messagebox.showinfo("Success", message)
                    self.account_operations_screen()
                else:
                    messagebox.showerror("Error", message)
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount!")
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Withdraw", 
                  command=process_withdraw).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Operations", 
                  command=self.account_operations_screen).pack(side='left', padx=10)
    
    def check_balance_screen(self):
        """Screen for checking account balance"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Account Balance", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Enter PIN to view balance:").grid(row=0, column=0, pady=10)
        pin_entry = ttk.Entry(form_frame, show="*", width=20)
        pin_entry.grid(row=0, column=1, pady=10, padx=10)
        
        def show_balance():
            pin = pin_entry.get()
            success, message = self.bank.check_balance(self.current_account.account_number, pin)
            if success:
                balance_frame = ttk.Frame(self.root)
                balance_frame.pack(pady=20)
                ttk.Label(balance_frame, text=message, font=('Arial', 12, 'bold')).pack()
            else:
                messagebox.showerror("Error", message)
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Check Balance", 
                  command=show_balance).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Operations", 
                  command=self.account_operations_screen).pack(side='left', padx=10)
    
    def transaction_history_screen(self):
        """Screen for displaying transaction history"""
        self.clear_screen()
        
        ttk.Label(self.root, text="Transaction History", style='Header.TLabel').pack(pady=20)
        
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="Enter PIN to view history:").grid(row=0, column=0, pady=10)
        pin_entry = ttk.Entry(form_frame, show="*", width=20)
        pin_entry.grid(row=0, column=1, pady=10, padx=10)
        
        def show_history():
            pin = pin_entry.get()
            success, message = self.bank.show_history(self.current_account.account_number, pin)
            if success:
                # Create scrollable text area for history
                history_window = tk.Toplevel(self.root)
                history_window.title("Transaction History")
                history_window.geometry("700x400")
                
                text_area = scrolledtext.ScrolledText(history_window, width=80, height=20)
                text_area.pack(padx=10, pady=10, fill='both', expand=True)
                text_area.insert(tk.INSERT, message)
                text_area.config(state='disabled')
            else:
                messagebox.showerror("Error", message)
        
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="View History", 
                  command=show_history).pack(side='left', padx=10)
        ttk.Button(button_frame, text="Back to Operations", 
                  command=self.account_operations_screen).pack(side='left', padx=10)
    
    def clear_screen(self):
        """Clear all widgets from the root window"""
        for widget in self.root.winfo_children():
            widget.destroy()
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

# Run the application
if __name__ == "__main__":
    app = BankGUI()
    app.run()