# 1. KIẾN TRÚC:
# BaseAccount (ABC) -> Định hình deposit() / withdraw().
#    ├── SavingsAccount -> Tài khoản Tiết kiệm (phạt rút 2%).
#    │     └── HybridAccount (Đa kế thừa từ SavingsAccount & Mixin).
#    ├── CreditAccount -> Tài khoản Tín dụng (thấu chi âm tiền).
#    └── DigitalPremiumMixin -> Mixin hoàn tiền cashback_reward().

# 2. CƠ CHẾ MRO (Thứ tự tìm kiếm hàm của HybridAccount):
#    - HybridAccount -> SavingsAccount -> DigitalPremiumMixin -> BaseAccount
#    - Python quét từ trái qua phải, gặp trước chạy trước, tránh xung đột.

# 3. DUCK TYPING (Cổng thanh toán):
#    - process_payment chỉ cần đối tượng có hàm execute_pay(), không check class.
#    - Thêm 100 cổng mới (Momo...) chỉ cần tạo Class mới có hàm này, 0 sửa code gốc.

from abc import ABC, abstractmethod

class BaseAccount(ABC):
    bank_name = "Vietcombank"
    def __init__(self, account_number, account_name):
        self.account_number =  account_number
        self.__account_name = ""
        self.account_name = account_name
        self.__balance = 0
        
    @property
    def balance(self):
        return self.__balance
    
    def _get_balance(self):
        return self.__balance

    def _set_balance(self, amount):
        self.__balance = amount
        
    @property
    def account_name(self):
        return self.__account_name
    
    @account_name.setter
    def account_name(self, value):
        value = value.strip()
        if not value:
            print('Tên không được để trống')
            return
        self.__account_name = value.upper()
    
    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10
    
    @classmethod 
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name
    
    def display_info(self):
        print(f'''Ngân hàng: {self.bank_name}
Số tài khoản: {self.account_number}
Chủ tài khoản: {self.account_name}
Số dư: {self.balance:,.0f}''')
        
    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance
    
    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance 
    
    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass
    
class SavingsAccount(BaseAccount):
    def __init__(self, account_number, account_name, interest_rate):
        super().__init__(account_number, account_name)
        self.interest_rate = interest_rate
        
    def deposit(self, amount):
        if amount <= 0:
            return False
        self._set_balance(self._get_balance() + amount)
        return True
    
    def withdraw(self, amount):
        if amount <= 0:
            return False
        penalty = amount * 0.02
        total = amount + penalty
        if self.balance < total:
            print('Số dư không đủ')
            return False
        self._set_balance(self._get_balance() - total)
        return True   
        
    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self._get_balance() + interest)
        return interest
    
class CreditAccount(BaseAccount):
    def __init__(self, account_number, account_name, credit_limit):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit
        
    def deposit(self, amount):
        if amount <= 0:
            return False
        self._set_balance(self._get_balance() + amount)
        return True

    def withdraw(self, amount):
        if amount <= 0:
            return False
        new_balance = self.balance - amount
        if new_balance < -self.credit_limit:
            print("Vượt quá hạn mức thấu chi cho phép")
            return False
        self._set_balance(new_balance)
        return True
    
class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            cashback = amount * 0.01
            self._set_balance(self._get_balance() + cashback)
            return cashback
        return 0
    
class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass

class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[VNPay] Thanh toán {amount:,.0f} VND")
        return account.withdraw(amount)
    
class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Viettel Money] Thanh toán {amount:,.0f} VND")
        return account.withdraw(amount)
    
def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
        
def open_account():
    choice = input('''--- CHỌN LOẠI TÀI KHOẢN ---
1. Savings Account (Tài khoản Tiết kiệm)
2. Credit Account (Tài khoản Tín dụng)
3. Hybrid Account (Tài khoản Đa năng)
Chọn loại tài khoản (1-3): ''')
    if choice not in ['1', '2', '3']:
        print('Lựa chọn không hợp lệ')
        return
    while True:
        account_number = input('Nhập số tài khoản 10 chữ số: ')
        if BaseAccount.validate_account_number(account_number):
            break
        print('Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số')
    account_name = input('Nhập tên chủ tài khoản: ')
    
    if choice == '1':
        interest_rate = float(input('Nhập lãi suất năm (ví dụ 0.05): '))
        account = SavingsAccount(account_number, account_name, interest_rate)
        print('Mở tài khoản Tiết kiệm thành công!')
        print(f'Chủ tài khoản: {account.account_name}')
        
    elif choice == '2':
        credit_limit = int(input('Nhập hạn mức tín dụng: '))
        account = CreditAccount(account_number, account_name, credit_limit)
        print('Mở tài khoản Tín dụng thành công!')
        
    elif choice == '3':
        interest_rate = float(input('Nhập lãi suất năm (ví dụ 0.05): '))
        account = HybridAccount(account_number, account_name, interest_rate)
        print('Mở tài khoản Đa năng thành công!')
    print(f'Chủ tài khoản: {account.account_name}')
    return account

def display_current_account_info(account):
    if not account:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return
    print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    account.display_info()
    if isinstance(account, SavingsAccount):
        print(f"Lãi suất: {account.interest_rate * 100}% / năm")
    elif isinstance(account, CreditAccount):
        print(f"Hạn mức tín dụng: {account.credit_limit:,.0f} VND")
        
def handle_transaction(account):
    if not account:
        print("Chưa có tài khoản hoạt động trong hệ thống. Vui lòng mở tài khoản trước!")
        return

    print("""--- GIAO DỊCH NẠP / RÚT TIỀN ---
1. Nạp tiền
2. Rút tiền""")
    tx_choice = input("Chọn giao dịch (1-2): ").strip()
    try:
        amount_input = input("Nhập số tiền cần rút: " if tx_choice == '2' else "Nhập số tiền nạp: ")
        amount = float(amount_input.replace(',', ''))
    except ValueError:
        print("Lỗi: Số tiền nhập vào không hợp lệ!")
        return

    if tx_choice == '1':
        if account.deposit(amount):
            print("Nạp tiền thành công!")
            if isinstance(account, HybridAccount):
                cashback = account.cashback_reward(amount)
                if cashback > 0:
                    print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
            print(f"Số dư mới: {account.balance:,.0f} VND")
        else:
            print("Giao dịch thất bại! Số tiền nạp phải lớn hơn 0.")

    elif tx_choice == '2':
        penalty = amount * 0.02
        
        if account.withdraw(amount):
            if isinstance(account, CreditAccount):
                print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
                print(f"Số tiền rút: {amount:,.0f} VND")
                print(f"Số dư hiện tại: {account.balance:,.0f} VND")
            
            # Gộp chung tất cả các loại tài khoản có tính chất Tiết kiệm (gồm cả Hybrid)
            elif isinstance(account, SavingsAccount):
                print("Rút tiền thành công!")
                print(f"Số tiền rút: {amount:,.0f} VND")
                print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
                print(f"Số dư còn lại: {account.balance:,.0f} VND")
    else:
        print("Lựa chọn giao dịch không hợp lệ.")
        
def handle_interest_accrual(account):
    if not account:
        print("Chưa có tài khoản hoạt động trong hệ thống. Vui lòng mở tài khoản trước!")
        return
    print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
    if isinstance(account, SavingsAccount):
        previous_balance = account.balance 
        interest_earned = account.apply_interest()
        print(f"Số dư trước tính lãi: {previous_balance:,.0f} VND")
        print(f"Lãi suất năm: {account.interest_rate * 100}%")
        print(f"Tiền lãi nhận được: +{interest_earned:,.0f} VND")
        print(f"Số dư mới sau khi cộng lãi: {account.balance:,.0f} VND")
    elif isinstance(account, CreditAccount):
        print("Tính năng không hỗ trợ! Loại tài khoản này không có tính chất sinh lãi tiết kiệm.")

def handle_account_overloading(account):
    if not account:
        print("Chưa có tài khoản hoạt động trong hệ thống. Vui lòng mở tài khoản trước!")
        return
    print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
    print(f"Tài khoản hiện tại (A): {account.account_name} (Số dư: {account.balance:,.0f} VND)")
    dummy_account = SavingsAccount("0987654321", "TRAN THI BINH", 0.05)
    dummy_account._set_balance(15000000)
    print(f"Chọn tài khoản đối ứng (B) từ danh sách hệ thống: {dummy_account.account_number} ({dummy_account.account_name} - Số dư: {dummy_account.balance:,.0f} VND)")
    if account < dummy_account:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
    else:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")
    total_money = account + dummy_account
    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_money:,.0f} VND.")

def process_payment(payment_gateway, account, amount):
    try:
        success = payment_gateway.execute_pay(account, amount)
        if success:
            print("Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {account.balance:,.0f} VND.")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
        
def handle_gateway_payment(account):
    if not account:
        print("Chưa có tài khoản hoạt động trong hệ thống. Vui lòng mở tài khoản trước!")
        return
    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
    print("1. Thanh toán qua VNPay")
    print("2. Thanh toán qua Viettel Money")
    gw_choice = input("Chọn cổng thanh toán (1-2): ").strip()
    try:
        bill_amount = float(input("Nhập số tiền hóa đơn: "))
    except ValueError:
        print("Lỗi: Số tiền nhập vào không hợp lệ!")
        return
    if gw_choice == '1':
        gateway = VNPayGateway()
    elif gw_choice == '2':
        gateway = ViettelMoneyGateway()
    else:
        print("Lựa chọn cổng thanh toán không hợp lệ.")
        return
    process_payment(gateway, account, bill_amount)

current_account = None

def main():
    global current_account
    while True:
        choice = input('''
===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====
1. Mở tài khoản mới (Chọn loại tài khoản)
2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)
3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)
4. Tích lũy / Áp dụng lãi suất định kỳ
5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)
6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)
7. Thoát chương trình
==============================================
Chọn chức năng (1-7): ''')
        match choice:
            case '1':
                current_account = open_account()
            case '2':
                display_current_account_info(current_account)
            case '3':
                handle_transaction(current_account)
            case '4':
                handle_interest_accrual(current_account)
            case '5':
                handle_account_overloading(current_account)
            case '6':
                handle_gateway_payment(current_account)
            case '7':
                print('Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!')
                break
            case _:
                print('Lựa chọn không hợp lệ')
                
if __name__ == '__main__':
    main()
                
                