import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import threading
import random
import math
from collections import deque
from PIL import Image, ImageTk

# اندازه هر رقم را 20 در 20 در نظر می‌گیریم
# یعنی هر عدد بعد از ساخته شدن، داخل یک تصویر مربعی 20×20 قرار می‌گیرد
dsize = 20

# چون قرار است عدد سه‌رقمی بسازیم، سه رقم کنار هم قرار می‌گیرند
# پس عرض تصویر کل برابر سه برابر اندازه یک رقم است
picW = dsize * 3

# ارتفاع تصویر کل همان ارتفاع یک رقم است
# چون رقم‌ها کنار هم قرار می‌گیرند، نه زیر هم
picH = dsize

# اینجا مشخص می‌کنیم هر عدد روی یک شبکه پیکسلی ساده چه شکلی داشته باشد
# هر رشته یک ردیف از شکل عدد است
# عدد 1 یعنی آن قسمت از عدد روشن است
# عدد 0 یعنی آن قسمت خاموش می‌ماند
# بعداً همین الگوی کوچک بزرگ‌تر می‌شود و به تصویر 20×20 تبدیل می‌شود
# مثلا برای عدد 2
#  111 
# 1   1
#     1
#    1 
#   1  
#  1   
# 11111
digit_patterns = {
    0: ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    1: ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    2: ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    3: ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    4: ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    5: ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    6: ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
    7: ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    8: ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    9: ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
}


def make_digit_pic(digit, size=20):
    # یک تصویر خالی برای رقم ساخته می‌شود
    digitPic = np.zeros((size, size), dtype=np.float32)

    # الگوی مربوط به همان رقم گرفته می‌شود
    pattern = digit_patterns[digit]

    # روی سطرهای الگو حرکت می‌کنیم
    for idx, row in enumerate(pattern):
        # روی ستون‌های همان سطر حرکت می‌کنیم
        for colIndex, value in enumerate(row):
            # فقط خانه‌هایی که مقدارشان 1 است باید روشن شوند
            if value == "1":
                # چون الگوی اولیه 7 ردیف دارد، جای این ردیف را در تصویر بزرگ‌تر حساب می‌کنیم
                rStart = int(idx * size / 7)
                rEnd = int((idx + 1) * size / 7)

                # چون الگوی اولیه 5 ستون دارد، جای این ستون را در تصویر بزرگ‌تر حساب می‌کنیم
                cStart = int(colIndex * size / 5)
                cEnd = int((colIndex + 1) * size / 5)

                # همان قسمت از تصویر روشن می‌شود
                digitPic[rStart:rEnd, cStart:cEnd] = 1.0

    return digitPic


# برای اینکه هر بار الگوی رقم‌ها را از اول نسازیم، یک بار همه را آماده نگه می‌داریم
dPics = {digit: make_digit_pic(digit, dsize) for digit in range(10)}


def split_number(number):
    """
    تصویر ورودی شامل هر سه رقم کنار هم است
    اما برای خروجی شبکه عدد را به سه بخش جدا تقسیم می‌کنیم
    چون تشخیص سه رقم جداگانه ساده‌تر از تشخیص یک عدد از بین 1000 حالت مختلف است
    در این حالت شبکه سه جواب 10 کلاسه می‌دهد
    یکی برای صدگان یکی برای دهگان و یکی برای یکان
    """
    # این خط فقط برای اطمینان است
    # اگر به هر دلیلی عدد خارج از محدوده وارد شود، آن را به محدوده مجاز برمی‌گردانیم
    number = int(max(0, min(999, number)))

    # رقم صدگان جدا می‌شود
    hundreds = (number // 100) % 10

    # رقم دهگان جدا می‌شود
    tens = (number // 10) % 10

    # رقم یکان جدا می‌شود
    units = number % 10

    return hundreds, tens, units


def make_number_pic(number):
    """  
    این تابع عدد سه‌رقمی را به یک تصویر پیکسلی تبدیل می‌کند
    و این تصویر به عنوان ورودی‌ به شبکه عصبی داده می‌شود
    """
    # عدد به سه رقم جدا تبدیل می‌شود
    hundreds, tens, units = split_number(number)

    # یک تصویر خالی برای کل عدد ساخته می‌شود
    numberPic = np.zeros((picH, picW), dtype=np.float32)

    # رقم صدگان در بخش اول تصویر قرار می‌گیرد
    numberPic[:, 0:dsize] = dPics[hundreds]

    # رقم دهگان در بخش دوم تصویر قرار می‌گیرد
    numberPic[:, dsize:2 * dsize] = dPics[tens]

    # رقم یکان در بخش سوم تصویر قرار می‌گیرد
    numberPic[:, 2 * dsize:3 * dsize] = dPics[units]

    return numberPic


def make_noisy_sample(pic, amount=0.04):
    # برای آموزش بهتر نویز گوسی به تصویر اضافه می‌کنیم
    # این کار باعث می‌شود شبکه فقط یک شکل کاملا ثابت را حفظ نکند
    noisyPic = pic + np.random.randn(*pic.shape).astype(np.float32) * amount

    # علاوه بر نویز گاهی تصویر را خیلی کم جابه‌جا می‌کنیم
    # این کار باعث می‌شود شبکه فقط جای دقیق پیکسل‌ها را حفظ نکند
    # و مقاوم‌تر باشد. این جابه‌جایی 30 درصد مواقع انجام می‌شود
    if random.random() < 0.3:
        # تصویر حداکثر یک پیکسل در جهت عمودی جابه‌جا می‌شود
        noisyPic = np.roll(noisyPic, random.randint(-1, 1), axis=0)
        # تصویر حداکثر یک پیکسل در جهت افقی جابه‌جا می‌شود
        noisyPic = np.roll(noisyPic, random.randint(-1, 1), axis=1)

    # بعد از اضافه شدن نویز، ممکن است بعضی مقدارها کمتر از 0 یا بیشتر از 1 شوند
    # برای همین مقدارها را دوباره داخل بازه مجاز نگه می‌داریم
    noisyPic = np.clip(noisyPic, 0, 1)

    return noisyPic


def make_one_hot(labels):
    # خروجی شبکه برای هر رقم 10 خانه دارد
    # هر خانه مربوط به یکی از رقم‌های 0 تا 9 است
    # برای همین جواب درست را هم به شکل بردار 10تایی می‌سازیم
    
    # برای هر جواب درست، یک بردار 10تایی ساخته می‌شود
    oneHot = np.zeros((len(labels), 10), dtype=np.float32)

    # در هر ردیف، خانه مربوط به رقم درست را 1 می‌کنیم
    # مثلا اگر جواب 3 باشد، خانه شماره 3 برابر 1 می‌شود
    oneHot[np.arange(len(labels)), labels] = 1.0

    return oneHot


def make_train_data(samplesPerNumber=20):
    # لیست داده‌های ورودی
    trainX = []

    # لیست جواب درست صدگان
    yHundreds = []

    # لیست جواب درست دهگان
    yTens = []

    # لیست جواب درست یکان
    yUnits = []

    # همه عددهای ممکن از 000 تا 999
    numbers = list(range(1000))

    # از هر عدد چند نمونه ساخته می‌شود
    for _ in range(samplesPerNumber):
        # ترتیب عددها را هر بار عوض می‌کنیم تا داده‌ها مرتب و تکراری وارد آموزش نشوند
        random.shuffle(numbers)

        # برای هر عدد یک تصویر آموزشی ساخته می‌شود
        for number in numbers:
            # تصویر عدد ساخته می‌شود و کمی نویز می‌گیرد
            samplePic = make_noisy_sample(make_number_pic(number))

            # تصویر عدد به صورت ماتریس 20×60 ساخته شده است
            # اما ورودی MLP باید یک بردار یک‌بعدی باشد
            # برای همین همه پیکسل‌ها را پشت سر هم قرار می‌دهیم
            trainX.append(samplePic.reshape(-1))

            # رقم‌های جواب درست جدا می‌شوند
            hundreds, tens, units = split_number(number)

            # هر رقم در لیست خودش ذخیره می‌شود
            yHundreds.append(hundreds)
            yTens.append(tens)
            yUnits.append(units)

    # داده‌ها به آرایه تبدیل می‌شوند
    trainX = np.array(trainX, dtype=np.float32)
    yHundreds = np.array(yHundreds, dtype=np.int32)
    yTens = np.array(yTens, dtype=np.int32)
    yUnits = np.array(yUnits, dtype=np.int32)

    # قبل از شروع آموزش، ترتیب نمونه‌ها را تصادفی می‌کنیم
    # اگر داده‌ها همیشه به ترتیب عددها وارد شبکه شوند، آموزش می‌تواند جهت‌دار شود
    # با این کار، نمونه‌های مختلف با ترتیب مخلوط وارد شبکه می‌شوند
    shuffleIndex = np.random.permutation(len(trainX))

    # در خروجی، هم تصویرهای ورودی را برمی‌گردانیم، هم جواب درست هر رقم را
    # جواب‌های one-hot برای محاسبه خطا و آموزش شبکه استفاده می‌شوند
    # جواب‌های عددی هم برای محاسبه دقت و مقایسه با خروجی شبکه نگه داشته می‌شوند
    return (
        trainX[shuffleIndex],
        make_one_hot(yHundreds[shuffleIndex]),
        make_one_hot(yTens[shuffleIndex]),
        make_one_hot(yUnits[shuffleIndex]),
        yHundreds[shuffleIndex],
        yTens[shuffleIndex],
        yUnits[shuffleIndex],
    )


class mlp:
    def __init__(self, inputSize, learnRate=0.01, hidden1=256, hidden2=128):
        # نرخ یادگیری شبکه
        self.learnRate = learnRate

        # وزن‌های لایه اول به صورت تصادفی ساخته می‌شوند
        # اندازه آن‌ها inputSize × hidden1 است
        # یعنی هر پیکسل ورودی به نورون‌های لایه اول وصل می‌شود
        # ضرب در sqrt(2 / inputSize) برای این است که مقدار اولیه وزن‌ها کنترل شود
        self.W1 = np.random.randn(inputSize, hidden1).astype(np.float32) * np.sqrt(2 / inputSize)

        # برای هر نورون لایه اول یک بایاس داریم
        # بایاس‌ها از صفر شروع می‌شوند و در زمان آموزش تغییر می‌کنند
        self.b1 = np.zeros((1, hidden1), dtype=np.float32)

        # وزن‌های لایه دوم ساخته می‌شوند
        # این بار ورودی لایه دوم همان خروجی لایه اول است
        # پس اندازه وزن‌ها hidden1 × hidden2 می‌شود
        self.W2 = np.random.randn(hidden1, hidden2).astype(np.float32) * np.sqrt(2 / hidden1)

        # برای هر نورون لایه دوم هم یک بایاس جدا داریم
        self.b2 = np.zeros((1, hidden2), dtype=np.float32)

        # سه خروجی جدا داریم؛ یکی برای صدگان، یکی برای دهگان، یکی برای یکان
        self.W3 = [np.random.randn(hidden2, 10).astype(np.float32) * np.sqrt(2 / hidden2) for _ in range(3)]

        # بایاس‌های سه خروجی
        self.b3 = [np.zeros((1, 10), dtype=np.float32) for _ in range(3)]

    def relu(self, x):
        # تابع فعال‌ساز ReLU مقدارهای منفی را صفر می‌کند
        return np.maximum(0, x)

    def softmax(self, x):
        # برای پایدارتر شدن محاسبه، بیشترین مقدار از همه کم می‌شود
        expVal = np.exp(x - np.max(x, axis=1, keepdims=True))

        # خروجی به شکل احتمال برای 10 رقم ساخته می‌شود
        return expVal / np.sum(expVal, axis=1, keepdims=True)

    def forward(self, xBatch):
        # ورودی را نگه می‌داریم چون در backpropagation لازم می‌شود
        self.xBatch = xBatch

        # ضرب ماتریسی انجام می‌دهیم
        # ورودی‌ها در وزن‌های لایه اول ضرب می‌شوند
        # بعد بایاس به نتیجه اضافه می‌شود
        self.z1 = xBatch @ self.W1 + self.b1

        # اعمال ReLU روی لایه اول
        self.a1 = self.relu(self.z1)

        # حالا خروجی فعال‌شده لایه اول وارد لایه دوم می‌شود
        # a1 در وزن‌های لایه دوم ضرب ماتریسی می‌شود
        # سپس بایاس لایه دوم به همه نمونه‌ها اضافه می‌شود
        self.z2 = self.a1 @ self.W2 + self.b2

        # اعمال ReLU روی لایه دوم
        self.a2 = self.relu(self.z2)

        # محاسبه سه خروجی شبکه
        self.outList = [self.softmax(self.a2 @ self.W3[i] + self.b3[i]) for i in range(3)]

        return self.outList

    def loss(self, outList, targetList):
        # مقدار خطا از میانگین خطای سه خروجی به دست می‌آید
        total = 0.0

        # برای هر خروجی، cross entropy محاسبه می‌شود
        # چون target فقط در خانه جواب درست مقدار 1 دارد
        # این ضرب باعث می‌شود فقط احتمال مربوط به جواب درست در محاسبه خطا اثر بگذارد
        # 1e-9 اضافه شده
        # تا اگر output صفر شد
        # log(0) رخ ندهد
        # اگر شبکه به جواب درست احتمال زیاد بدهد، خطا کم می‌شود
        # اگر احتمال کمی بدهد، خطا زیاد می‌شود
        for output, target in zip(outList, targetList):
            total += -np.mean(np.sum(target * np.log(output + 1e-9), axis=1))

        # چون سه خروجی داریم، میانگین آن‌ها را برمی‌گردانیم
        return total / 3

    def backward(self, targetList):
        """    
        این تابع خطا را از خروجی شبکه به عقب برمی‌گرداند
        و با استفاده از آن وزن‌ها و بایاس‌ها را اصلاح می‌کند
        """
        # تعداد نمونه‌هایی که در این مرحله وارد شبکه شده‌اند
        # هر ردیف از xBatch یک تصویر آموزشی است
        batchSize = self.xBatch.shape[0]

        # اول یک آرایه صفر مثل خروجی لایه دوم می‌سازیم
        # چون شبکه سه خروجی جدا دارد، خطای هر سه خروجی باید به لایه دوم برگردد
        # پس خطاهای مربوط به صدگان، دهگان و یکان را در این متغیر جمع می‌کنیم
        da2 = np.zeros_like(self.a2)

        # شبکه سه خروجی دارد:
        # خروجی اول برای صدگان، خروجی دوم برای دهگان، خروجی سوم برای یکان
        # برای همین این حلقه، بخش خروجی را برای هر سه رقم جداگانه بررسی می‌کند
        for i in range(3):

            # مشتق خطا نسبت به خروجی حساب می‌شود برای اصلاح وزن‌ها در backpropagation
            dz3 = (self.outList[i] - targetList[i]) / 3

            # گرادیان وزن‌های خروجی حساب می‌شود
            # a2 خروجی لایه دوم است
            # dz3 مقدار خطای خروجی فعلی را نشان می‌دهد
            # تقسیم بر batchSize باعث می‌شود
            # میانگین تغییرات روی کل batch حساب شود
            dW3 = self.a2.T @ dz3 / batchSize

            # گرادیان بایاس خروجی حساب می‌شود
            # برای بایاس، میانگین خطاهای batch کافی است
            db3 = np.mean(dz3, axis=0, keepdims=True)

            # خطای خروجی فعلی باید به لایه قبلی هم منتقل شود
            # چون سه خروجی داریم، سهم خطای هر سه خروجی در da2 جمع می‌شود
            da2 += dz3 @ self.W3[i].T

            # وزن‌های خروجی با استفاده از گرادیان اصلاح می‌شوند
            # learnRate مشخص می‌کند این اصلاح با چه شدتی انجام شود
            self.W3[i] -= self.learnRate * dW3

            # بایاس خروجی هم مثل وزن‌ها به‌روزرسانی می‌شود
            self.b3[i] -= self.learnRate * db3

        # حالا خطای جمع‌شده خروجی‌ها به لایه دوم رسیده است
        # چون بعد از z2 تابع ReLU داشتیم
        # باید اثر مشتق ReLU هم اعمال شود
        # مشتق ReLU برای مقدارهای مثبت برابر 1 و برای مقدارهای منفی یا صفر برابر 0 است
        dz2 = da2 * (self.z2 > 0)

        # گرادیان وزن‌های لایه دوم حساب می‌شود
        # ورودی این لایه a1 بوده 
        # و خطای آن dz2 است
        dW2 = self.a1.T @ dz2 / batchSize

        # گرادیان بایاس لایه دوم
        db2 = np.mean(dz2, axis=0, keepdims=True)

        # خطای لایه دوم به لایه اول برگردانده می‌شود
        # برای این کار خطا در ترانهاده وزن‌های لایه دوم ضرب می‌شود
        da1 = dz2 @ self.W2.T

        # چون در لایه اول هم ReLU داشتیم
        # مشتق ReLU برای لایه اول هم اعمال می‌شود
        dz1 = da1 * (self.z1 > 0)

        # گرادیان وزن‌های لایه اول حساب می‌شود
        # ورودی اصلی شبکه xBatch بوده 
        # و خطای لایه اول dz1 است
        dW1 = self.xBatch.T @ dz1 / batchSize

        # گرادیان بایاس لایه اول
        db1 = np.mean(dz1, axis=0, keepdims=True)

        # وزن‌ها و بایاس‌های لایه دوم اصلاح می‌شوند
        self.W2 -= self.learnRate * dW2
        self.b2 -= self.learnRate * db2

        # وزن‌ها و بایاس‌های لایه اول هم اصلاح می‌شوند
        self.W1 -= self.learnRate * dW1
        self.b1 -= self.learnRate * db1

    def predict(self, x):
        # اول تصویر ورودی را از شبکه عبور می‌دهیم
        outList = self.forward(x)

        # برای هر بخش از خروجی، عددی را انتخاب می‌کنیم که بیشترین احتمال را دارد
        # مثلا اگر در خروجی صدگان، خانه شماره 4 بیشترین مقدار را داشته باشد
        # یعنی شبکه رقم صدگان را 4 تشخیص داده است
        digits = [int(np.argmax(output[0])) for output in outList]

        # بیشترین احتمال هر خروجی را هم به عنوان میزان اطمینان نگه می‌داریم
        # این عدد نشان می‌دهد شبکه چقدر به تشخیص خودش مطمئن بوده است
        confidences = [float(np.max(output[0])) for output in outList]

        return digits, confidences


class DigitApp(tk.Tk):
    # رنگ‌های اصلی برنامه
    BG = "#0a0d14"
    PANEL = "#111827"
    DARK = "#0d1117"
    BORDER = "#1e2d45"
    CYAN = "#00f0ff"
    PINK = "#ff3cac"
    PURPLE = "#7928ca"
    GREEN = "#00ff88"
    RED = "#ff4560"
    YELLOW = "#ffe44e"
    TEXT = "#e2e8f0"

    def __init__(self):
        super().__init__()

        # عنوان پنجره برنامه
        self.title("3-Digit MLP Recognizer — Step by Step")

        # رنگ پس‌زمینه پنجره
        self.configure(bg=self.BG)

        # اندازه ثابت پنجره
        self.winW = 920
        self.winH = 640

        # پنجره وسط صفحه قرار می‌گیرد
        self.center_window(self.winW, self.winH)

        # اندازه پنجره قابل تغییر نیست
        self.resizable(False, False)

        # مدل شبکه در ابتدا وجود ندارد
        self.model = None

        # این متغیر مشخص می‌کند شبکه در حال آموزش است یا نه
        self.isTraining = False

        # تاریخچه خطا برای رسم نمودار
        self.lossHistory = deque(maxlen=200)

        # تاریخچه دقت برای رسم نمودار
        self.accHistory = deque(maxlen=200)

        # شماره epoch فعلی
        self.currentEpoch = 0

        # مقدار خطای فعلی
        self.currentLoss = 0

        # مقدار دقت فعلی
        self.currentAcc = 0

        # اندازه هر پیکسل در preview
        self.pixelSize = 5

        # ساخت اجزای رابط کاربری
        self.make_ui()

        # بعد از باز شدن برنامه، راهنما نمایش داده می‌شود
        self.after(300, self.show_guide)

    def center_window(self, winW, winH):
        # اول اطلاعات پنجره به‌روز می‌شود
        self.update_idletasks()

        # اندازه صفحه نمایش گرفته می‌شود
        screenW = self.winfo_screenwidth()
        screenH = self.winfo_screenheight()

        # مختصات شروع برای وسط قرار دادن پنجره
        startX = (screenW // 2) - (winW // 2)
        startY = (screenH // 2) - (winH // 2)

        # اندازه و موقعیت پنجره تنظیم می‌شود
        self.geometry(f"{winW}x{winH}+{startX}+{startY}")

    def make_card(self, parent, title):
        # قاب بیرونی کارت برای خط دور استفاده می‌شود
        outerFrame = tk.Frame(parent, bg=self.BORDER, padx=1, pady=1)

        # قاب داخلی محتوای کارت را نگه می‌دارد
        innerFrame = tk.Frame(outerFrame, bg=self.PANEL, padx=8, pady=6)

        # کارت داخل بخش خودش قرار می‌گیرد
        outerFrame.pack(fill="x", pady=3)
        innerFrame.pack(fill="both")

        # عنوان کارت نوشته می‌شود
        tk.Label(
            innerFrame,
            text=title,
            font=("Courier New", 8, "bold"),
            fg=self.CYAN,
            bg=self.PANEL,
        ).pack(anchor="w", pady=(0, 5))

        return innerFrame

    def make_button(self, parent, text, color, commandFunc):
        # همه دکمه‌ها با ظاهر یکسان ساخته می‌شوند
        return tk.Button(
            parent,
            text=text,
            font=("Courier New", 9, "bold"),
            fg=color,
            bg=self.DARK,
            activeforeground="white",
            activebackground=color,
            relief="flat",
            bd=0,
            padx=8,
            pady=7,
            command=commandFunc,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=color,
        )

    def make_spinbox(self, parent, var, start, end, width=6):
        # Spinbox برای گرفتن عدد از کاربر استفاده می‌شود
        return tk.Spinbox(
            parent,
            from_=start,
            to=end,
            textvariable=var,
            width=width,
            font=("Courier New", 9),
            fg=self.TEXT,
            bg=self.DARK,
            insertbackground=self.TEXT,
            buttonbackground=self.BORDER,
            relief="flat",
            highlightthickness=1,
            highlightbackground=self.BORDER,
        )

    def make_ui(self):
        # کل صفحه از header و دو ستون اصلی ساخته می‌شود
        self.make_header()

        # قاب اصلی صفحه
        mainFrame = tk.Frame(self, bg=self.BG)
        mainFrame.pack(fill="both", expand=True, padx=14, pady=6)

        # ستون سمت چپ صفحه
        leftFrame = tk.Frame(mainFrame, bg=self.BG, width=532)
        leftFrame.pack(side="left", fill="y", padx=(0, 10))
        leftFrame.pack_propagate(False)

        # ستون سمت راست صفحه
        rightFrame = tk.Frame(mainFrame, bg=self.BG, width=350)
        rightFrame.pack(side="left", fill="y")
        rightFrame.pack_propagate(False)

        # در چیدمان برنامه، بخش انتخاب عدد در سمت چپ و تنظیمات آموزش در سمت راست ساخته شده است
        self.make_number_side(leftFrame)
        self.make_train_side(rightFrame)

    def make_header(self):
        # قاب بالای برنامه
        headerFrame = tk.Frame(self, bg=self.BG)
        headerFrame.pack(fill="x", padx=14, pady=(8, 2))

        # بخش اول عنوان
        tk.Label(
            headerFrame,
            text="3-DIGIT",
            font=("Courier New", 9, "bold"),
            fg=self.CYAN,
            bg=self.BG,
        ).pack(side="left")

        # بخش اصلی عنوان
        tk.Label(
            headerFrame,
            text=" MLP ",
            font=("Courier New", 22, "bold"),
            fg=self.TEXT,
            bg=self.BG,
        ).pack(side="left")

        # بخش آخر عنوان
        tk.Label(
            headerFrame,
            text="RECOGNIZER",
            font=("Courier New", 9, "bold"),
            fg=self.PINK,
            bg=self.BG,
        ).pack(side="left")

        # متن کوچک سمت راست
        tk.Label(
            headerFrame,
            text="STEP-BY-STEP · H/T/U",
            font=("Courier New", 8, "bold"),
            fg=self.TEXT,
            bg=self.BG,
        ).pack(side="right")

        # خط رنگی زیر header
        tk.Frame(self, bg=self.PINK, height=2).pack(fill="x", padx=14)

    def make_train_side(self, parent):
        # کارت تنظیمات آموزش
        trainCard = self.make_card(parent, "STEP 2 — TRAINING SETTINGS")

        # قاب تنظیمات عددی
        configFrame = tk.Frame(trainCard, bg=self.PANEL)
        configFrame.pack(fill="x", pady=(0, 6))

        # تعداد epochها
        self.epochsVar = tk.IntVar(value=20)

        # نرخ یادگیری
        self.lrVar = tk.DoubleVar(value=0.01)

        # تعداد نمونه برای هر عدد
        self.samplesVar = tk.IntVar(value=20)

        # اطلاعات سه ورودی تنظیمات
        items = [
            ("EPOCHS", self.epochsVar, 1, 100),
            ("LR", self.lrVar, 0.0001, 1.0),
            ("SAMPLES/CLS", self.samplesVar, 1, 50),
        ]

        # هر تنظیم داخل یک جعبه کوچک گذاشته می‌شود
        for col, (labelText, var, lowVal, highVal) in enumerate(items):
            settingBox = tk.Frame(configFrame, bg=self.PANEL)
            settingBox.grid(row=0, column=col, padx=6, sticky="w")

            # نام تنظیم نوشته می‌شود
            tk.Label(
                settingBox,
                text=labelText,
                font=("Courier New", 7, "bold"),
                fg=self.TEXT,
                bg=self.PANEL,
            ).pack(anchor="w")

            # برای نرخ یادگیری باید گام اعشاری داشته باشیم
            if labelText == "LR":
                spinBox = tk.Spinbox(
                    settingBox,
                    from_=lowVal,
                    to=highVal,
                    increment=0.001,
                    textvariable=var,
                    width=7,
                    format="%.4f",
                    font=("Courier New", 9),
                    fg=self.TEXT,
                    bg=self.DARK,
                    relief="flat",
                    buttonbackground=self.BORDER,
                    highlightthickness=1,
                    highlightbackground=self.BORDER,
                )
            else:
                spinBox = self.make_spinbox(settingBox, var, lowVal, highVal, width=6)

            # ورودی عددی نمایش داده می‌شود
            spinBox.pack()

        # دکمه شروع آموزش
        self.trainButton = self.make_button(trainCard, "STEP 3 — TRAIN NETWORK", self.CYAN, self.start_training)
        self.trainButton.pack(fill="x", pady=(0, 6))

        # تنظیم ظاهر progress bar
        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Neon.Horizontal.TProgressbar",
            troughcolor=self.BORDER,
            background=self.CYAN,
            bordercolor=self.BORDER,
        )

        # مقدار progress bar
        self.progressValue = tk.DoubleVar(value=0)

        # progress bar آموزش
        ttk.Progressbar(
            trainCard,
            variable=self.progressValue,
            maximum=100,
            style="Neon.Horizontal.TProgressbar",
        ).pack(fill="x", pady=(0, 6))

        # متن وضعیت برنامه
        self.statusText = tk.StringVar(value="Step 1: choose a number, then train the network")

        # نمایش وضعیت
        tk.Label(
            trainCard,
            textvariable=self.statusText,
            font=("Courier New", 7, "bold"),
            fg=self.YELLOW,
            bg=self.PANEL,
            wraplength=300,
            justify="left",
        ).pack(anchor="w")

        # کارت مقادیر عددی آموزش
        metricCard = self.make_card(parent, "LIVE METRICS")
        metricRow = tk.Frame(metricCard, bg=self.PANEL)
        metricRow.pack(fill="x")

        # نمایش loss
        self.lossLabel = self.make_metric_box(metricRow, "LOSS", self.RED)

        # نمایش accuracy
        self.accLabel = self.make_metric_box(metricRow, "3-DIGIT ACC", self.GREEN)

        # نمایش epoch
        self.epochLabel = self.make_metric_box(metricRow, "EPOCH", self.CYAN)

        # کارت نمودار آموزش
        chartCard = self.make_card(parent, "TRAINING CURVES")

        # canvas نمودار
        self.chartCanvas = tk.Canvas(chartCard, width=315, height=150, bg=self.DARK, highlightthickness=0)
        self.chartCanvas.pack()

        # نمودار اولیه رسم می‌شود
        self.draw_chart()

    def make_metric_box(self, parent, labelText, color):
        # هر مقدار عددی داخل یک جعبه کوچک نمایش داده می‌شود
        metricFrame = tk.Frame(parent, bg=self.DARK, padx=8, pady=5)
        metricFrame.pack(side="left", expand=True, fill="x", padx=3)

        # نام معیار
        tk.Label(
            metricFrame,
            text=labelText,
            font=("Courier New", 6, "bold"),
            fg=self.TEXT,
            bg=self.DARK,
        ).pack()

        # مقدار معیار
        valueLabel = tk.Label(metricFrame, text="—", font=("Courier New", 12, "bold"), fg=color, bg=self.DARK)
        valueLabel.pack()

        return valueLabel

    def make_number_side(self, parent):
        # کارت انتخاب عدد سه رقمی
        numberCard = self.make_card(parent, "STEP 1 — SELECT A 3-DIGIT NUMBER")

        # قاب نمایش سه رقم
        digitFrame = tk.Frame(numberCard, bg=self.DARK, padx=10, pady=7, highlightthickness=2, highlightbackground=self.CYAN)
        digitFrame.pack(fill="x")

        # متغیرهای سه رقم
        self.digitVars = [tk.IntVar(value=0), tk.IntVar(value=0), tk.IntVar(value=0)]

        # عنوان و رنگ هر رقم
        digitInfos = zip(["HUNDREDS", "TENS", "UNITS"], self.digitVars, [self.CYAN, self.PINK, self.PURPLE])

        # برای هر رقم یک spinbox ساخته می‌شود
        for name, var, color in digitInfos:
            digitBox = tk.Frame(digitFrame, bg=self.DARK)
            digitBox.pack(side="left", expand=True)

            # نام رقم
            tk.Label(
                digitBox,
                text=name,
                font=("Courier New", 6, "bold"),
                fg=self.TEXT,
                bg=self.DARK,
            ).pack()

            # مقدار رقم
            spinBox = tk.Spinbox(
                digitBox,
                from_=0,
                to=9,
                textvariable=var,
                wrap=True,
                width=3,
                font=("Courier New", 28, "bold"),
                fg=color,
                bg="#050810",
                justify="center",
                buttonbackground=self.BORDER,
                relief="flat",
                command=self.refresh_preview,
                highlightthickness=1,
                highlightbackground=color,
            )
            spinBox.pack()

            # اگر کاربر عدد را دستی تایپ کند، preview هم به‌روز شود
            spinBox.bind("<KeyRelease>", lambda event: self.after(10, self.refresh_preview))

        # ردیف دکمه‌ها
        buttonRow = tk.Frame(numberCard, bg=self.PANEL)
        buttonRow.pack(fill="x", pady=(7, 0))

        # دکمه عدد تصادفی
        self.make_button(buttonRow, "🎲 RANDOM", self.PURPLE, self.random_number).pack(side="left", expand=True, fill="x", padx=(0, 4))

        # دکمه پاک کردن
        self.make_button(buttonRow, "🧹 CLEAR", self.TEXT, self.clear_all).pack(side="left", expand=True, fill="x", padx=4)

        # دکمه تشخیص
        self.make_button(buttonRow, "STEP 4 — RECOGNIZE", self.PINK, self.recognize_number).pack(side="left", expand=True, fill="x", padx=(4, 0))

        # کارت نمایش تصویر پیکسلی
        previewCard = self.make_card(parent, "PIXEL PREVIEW — what the MLP sees")

        # canvas نمایش تصویر عدد
        self.previewCanvas = tk.Canvas(
            previewCard,
            width=picW * self.pixelSize,
            height=picH * self.pixelSize,
            bg="#050810",
            highlightthickness=1,
            highlightbackground=self.BORDER,
        )
        self.previewCanvas.pack()

        # preview اولیه رسم می‌شود
        self.refresh_preview()

        # کارت نتیجه تشخیص
        resultCard = self.make_card(parent, "RECOGNITION RESULT")

        # canvas نتیجه
        self.resultCanvas = tk.Canvas(resultCard, width=315, height=105, bg=self.DARK, highlightthickness=0)
        self.resultCanvas.pack()

        # حالت اولیه نتیجه
        self.draw_idle_result()

        # کارت درصد اطمینان سه رقم
        confCard = self.make_card(parent, "DIGIT CONFIDENCE")

        # لیبل‌های confidence در این لیست نگه داشته می‌شوند
        self.confLabels = []

        # برای هر رقم یک خط confidence ساخته می‌شود
        for title in ["Hundreds", "Tens", "Units"]:
            confLabel = tk.Label(confCard, text=f"{title}: —", font=("Courier New", 8, "bold"), fg=self.TEXT, bg=self.PANEL)
            confLabel.pack(anchor="w", pady=1)
            self.confLabels.append(confLabel)

    def show_guide(self):
        # پنجره راهنمای برنامه
        guideWin = tk.Toplevel(self)
        guideWin.title("راهنمای برنامه")
        guideWin.configure(bg="#f8fafc")
        guideWin.resizable(False, False)

        # تصویر راهنما از فایل خوانده می‌شود
        guideImg = Image.open("guide.png").convert("RGB")

        # تصویر را فقط در حدی کوچک می‌کنیم که داخل پنجره جا شود
        # نسبت طول و عرض تصویر هم حفظ می‌شود تا کشیده و بی‌کیفیت نشود
        guideImg.thumbnail((600, 550), Image.Resampling.LANCZOS)

        # اندازه پنجره را بر اساس اندازه واقعی تصویر تنظیم می‌کنیم
        imgW, imgH = guideImg.size
        guideWin.geometry(f"{imgW + 50}x{imgH + 90}")

        # تصویر برای نمایش آماده می‌شود
        guidePhoto = ImageTk.PhotoImage(guideImg)

        # تصویر در پنجره راهنما نمایش داده می‌شود
        guideLabel = tk.Label(guideWin, image=guidePhoto, bg="#f8fafc")
        guideLabel.image = guidePhoto
        guideLabel.pack(pady=15)

        # دکمه بستن راهنما
        tk.Button(
            guideWin,
            text="خروج",
            font=("Tahoma", 11, "bold"),
            bg="#2563eb",
            fg="white",
            command=guideWin.destroy,
        ).pack()

    def get_number(self):
        # عدد انتخاب‌شده از سه spinbox خوانده می‌شود
        digits = []

        # هر رقم جداگانه خوانده می‌شود
        for var in self.digitVars:
            try:
                # مقدار رقم باید بین 0 و 9 بماند
                digits.append(max(0, min(9, int(var.get()))))
            except Exception:
                # اگر ورودی نامعتبر بود، صفر در نظر گرفته می‌شود
                digits.append(0)

        # سه رقم به عدد سه‌رقمی تبدیل می‌شوند
        return digits[0] * 100 + digits[1] * 10 + digits[2]

    def set_number(self, number):
        # عدد داده‌شده به سه رقم تبدیل می‌شود
        digits = split_number(number)

        # مقدار هر spinbox تنظیم می‌شود
        for var, digit in zip(self.digitVars, digits):
            var.set(digit)

        # بعد از تغییر عدد، preview دوباره رسم می‌شود
        self.refresh_preview()

    def random_number(self):
        # یک عدد تصادفی بین 0 تا 999 ساخته می‌شود
        self.set_number(random.randint(0, 999))

        # خروجی قبلی پاک می‌شود
        self.draw_idle_result()

        # confidence قبلی پاک می‌شود
        self.clear_confidence()

    def clear_all(self):
        # عدد روی 000 قرار داده می‌شود
        self.set_number(0)

        # نتیجه قبلی پاک می‌شود
        self.draw_idle_result()

        # confidence قبلی پاک می‌شود
        self.clear_confidence()

        # پیام وضعیت تغییر می‌کند
        self.statusText.set("Cleared — enter a number or choose RANDOM")

    def refresh_preview(self):
        # تصویر عدد فعلی ساخته می‌شود
        numberPic = make_number_pic(self.get_number())

        # canvas قبلی پاک می‌شود
        self.previewCanvas.delete("all")

        # رنگ‌های سه رقم
        colors = [(0, 240, 255), (255, 60, 172), (121, 40, 202)]

        # روی همه پیکسل‌های تصویر حرکت می‌کنیم
        for y in range(picH):
            for x in range(picW):
                # فقط پیکسل‌های روشن رسم می‌شوند
                if numberPic[y, x] > 0.02:
                    # رنگ بر اساس این که پیکسل متعلق به کدام رقم است انتخاب می‌شود
                    r, g, b = colors[x // dsize]

                    # یک مربع کوچک برای همان پیکسل رسم می‌شود
                    self.previewCanvas.create_rectangle(
                        x * self.pixelSize,
                        y * self.pixelSize,
                        (x + 1) * self.pixelSize,
                        (y + 1) * self.pixelSize,
                        fill=f"#{r:02x}{g:02x}{b:02x}",
                        outline="",
                    )

        # خط جداکننده بین رقم‌ها رسم می‌شود
        for x in [dsize * self.pixelSize, 2 * dsize * self.pixelSize]:
            self.previewCanvas.create_line(x, 0, x, picH * self.pixelSize, fill=self.BORDER, dash=(3, 3))

    def draw_idle_result(self):
        # canvas نتیجه پاک می‌شود
        self.resultCanvas.delete("all")

        # علامت سوال حالت اولیه است
        self.resultCanvas.create_text(157, 42, text="?", font=("Courier New", 44, "bold"), fill=self.BORDER)

        # راهنمای کوچک داخل کادر نتیجه
        self.resultCanvas.create_text(157, 82, text="1 select → 2 train → 3 recognize", font=("Courier New", 8), fill=self.TEXT)

    def clear_confidence(self):
        # مقدار confidence هر سه رقم پاک می‌شود
        for name, label in zip(["Hundreds", "Tens", "Units"], self.confLabels):
            label.config(text=f"{name}: —")

    def recognize_number(self):
        # اگر شبکه هنوز آموزش ندیده باشد، تشخیص انجام نمی‌شود
        if self.model is None:
            messagebox.showwarning("No Model", "Please train the network first.")
            return

        # عدد واقعی از ورودی کاربر خوانده می‌شود
        realNumber = self.get_number()

        # تصویر همان عدد ساخته و به ورودی شبکه تبدیل می‌شود
        x = make_number_pic(realNumber).reshape(1, -1).astype(np.float32)

        # شبکه سه رقم را پیش‌بینی می‌کند
        digits, confidences = self.model.predict(x)

        # سه رقم پیش‌بینی‌شده به عدد سه‌رقمی تبدیل می‌شوند
        predictedNumber = digits[0] * 100 + digits[1] * 10 + digits[2]

        # بررسی می‌کنیم جواب درست بوده یا نه
        isCorrect = predictedNumber == realNumber

        # رنگ نتیجه بر اساس درست یا غلط بودن انتخاب می‌شود
        resultColor = self.GREEN if isCorrect else self.RED

        # میانگین confidence سه رقم
        avgConfidence = sum(confidences) / 3

        # نتیجه قبلی پاک می‌شود
        self.resultCanvas.delete("all")

        # عدد تشخیص داده‌شده نمایش داده می‌شود
        self.resultCanvas.create_text(157, 34, text=f"{predictedNumber:03d}", font=("Courier New", 36, "bold"), fill=resultColor)

        # درست یا غلط بودن نتیجه نمایش داده می‌شود
        self.resultCanvas.create_text(
            157,
            67,
            text=("✓ CORRECT" if isCorrect else f"✗ actual: {realNumber:03d}"),
            font=("Courier New", 9, "bold"),
            fill=resultColor,
        )

        # قاب نوار confidence
        self.resultCanvas.create_rectangle(45, 84, 270, 95, outline=self.BORDER, fill="#050810")

        # مقدار پر شدن نوار بر اساس confidence است
        self.resultCanvas.create_rectangle(45, 84, 45 + int(225 * avgConfidence), 95, outline="", fill=resultColor if isCorrect else self.YELLOW)

        # confidence هر رقم جداگانه نوشته می‌شود
        for title, digit, conf, label in zip(["Hundreds", "Tens", "Units"], digits, confidences, self.confLabels):
            label.config(text=f"{title}: {digit}    confidence: {conf * 100:.1f}%")

    def start_training(self):
        # اگر آموزش در حال اجرا باشد، دوباره شروع نمی‌کنیم
        if self.isTraining:
            return

        # وضعیت آموزش فعال می‌شود
        self.isTraining = True

        # دکمه آموزش غیرفعال می‌شود
        self.trainButton.config(state="disabled", text="⏳ TRAINING...")

        # progress از صفر شروع می‌شود
        self.progressValue.set(0)

        # نمودارهای قبلی پاک می‌شوند
        self.lossHistory.clear()
        self.accHistory.clear()
        self.draw_chart()

        # آموزش در یک thread جدا اجرا می‌شود تا GUI قفل نشود
        threading.Thread(target=self.train_thread, daemon=True).start()

    def train_thread(self):
        # تنظیمات آموزش خوانده می‌شود
        samplesPerNumber = int(self.samplesVar.get())
        epochs = int(self.epochsVar.get())
        learnRate = float(self.lrVar.get())

        # پیام وضعیت تغییر می‌کند
        self.statusText.set("Generating dataset...")

        # داده آموزشی ساخته می‌شود
        trainX, yHundredsHot, yTensHot, yUnitsHot, yHundreds, yTens, yUnits = make_train_data(samplesPerNumber)

        # مدل شبکه ساخته می‌شود
        self.model = mlp(picW * picH, learnRate=learnRate)

        # تعداد کل نمونه‌ها
        dCount = len(trainX)

        # اندازه batch
        batchSize = 512

        # تعداد کل batchها 
        tBatches = epochs * math.ceil(dCount / batchSize)

        # تعداد batchهای انجام‌شده
        done = 0

        # حلقه اصلی epochها
        for ep in range(epochs):
            # در شروع هر epoch ترتیب داده‌ها عوض می‌شود
            shuffleIndex = np.random.permutation(dCount)
            trainX = trainX[shuffleIndex]
            yHundredsHot = yHundredsHot[shuffleIndex]
            yTensHot = yTensHot[shuffleIndex]
            yUnitsHot = yUnitsHot[shuffleIndex]
            yHundreds = yHundreds[shuffleIndex]
            yTens = yTens[shuffleIndex]
            yUnits = yUnits[shuffleIndex]

            # مجموع loss این epoch
            totalLoss = 0.0

            # تعداد جواب‌های کاملا درست
            correctCount = 0

            # داده‌ها به صورت batch وارد شبکه می‌شوند
            for start in range(0, dCount, batchSize):
                # ورودی batch
                xBatch = trainX[start:start + batchSize]

                # خروجی‌های درست batch
                targetList = [
                    yHundredsHot[start:start + batchSize],
                    yTensHot[start:start + batchSize],
                    yUnitsHot[start:start + batchSize],
                ]

                # forwardمرحله 
                outList = self.model.forward(xBatch)

                # محاسبه loss همین batch و اضافه کردن به کل loss
                totalLoss += self.model.loss(outList, targetList) * len(xBatch)

                # جواب پیش‌بینی‌شده برای هر سه رقم
                predH, predT, predU = [np.argmax(output, axis=1) for output in outList]

                # وقتی جواب درست حساب می‌شود که هر سه رقم درست باشند
                correctCount += np.sum(
                    (predH == yHundreds[start:start + batchSize])
                    & (predT == yTens[start:start + batchSize])
                    & (predU == yUnits[start:start + batchSize])
                )

                # backpropagationمرحله 
                self.model.backward(targetList)

                # یک batch انجام شد
                done += 1

                # مقدار progress bar به‌روز می‌شود
                self.progressValue.set(done / tBatches * 100)

            # میانگین loss برای کل epoch
            self.currentLoss = totalLoss / dCount

            # دقت تشخیص کل عدد سه رقمی
            self.currentAcc = correctCount / dCount * 100

            # شماره epoch فعلی
            self.currentEpoch = ep + 1

            # ذخیره تاریخچه برای نمودار
            self.lossHistory.append(self.currentLoss)
            self.accHistory.append(self.currentAcc)

            # به‌روزرسانی مقدارهای آموزشی در رابط کاربری از طریق thread اصلی
            self.after(0, self.update_metrics)

            # متن وضعیت به‌روز می‌شود
            self.statusText.set(f"Epoch {ep + 1}/{epochs}  loss={self.currentLoss:.3f}  acc={self.currentAcc:.1f}%")

        # آموزش تمام شد
        self.isTraining = False

        # ظاهر دکمه و وضعیت نهایی  به‌روز می‌شود
        self.after(0, self.finish_training)

    def update_metrics(self):
        # مقدار loss نوشته می‌شود
        self.lossLabel.config(text=f"{self.currentLoss:.3f}")

        # مقدار accuracy نوشته می‌شود
        self.accLabel.config(text=f"{self.currentAcc:.1f}%")

        # شماره epoch نوشته می‌شود
        self.epochLabel.config(text=str(self.currentEpoch))

        # نمودار آموزش دوباره رسم می‌شود
        self.draw_chart()

    def finish_training(self):
        # دکمه آموزش دوباره فعال می‌شود
        self.trainButton.config(state="normal", text="STEP 3 — TRAIN NETWORK")

        # پیام اتمام آموزش نوشته می‌شود
        self.statusText.set(f"✓ Training done! Accuracy={self.currentAcc:.1f}% — now click STEP 4")

        # progress bar کامل می‌شود
        self.progressValue.set(100)

    def draw_chart(self):
        # canvas نمودار پاک می‌شود
        chart = self.chartCanvas
        chart.delete("all")

        # اندازه‌های نمودار
        canvasW = 315
        canvasH = 150
        pad = 22

        # محور عمودی رسم می‌شود
        chart.create_line(pad, pad, pad, canvasH - pad, fill=self.BORDER)

        # محور افقی رسم می‌شود
        chart.create_line(pad, canvasH - pad, canvasW - pad, canvasH - pad, fill=self.BORDER)

        # عنوان loss
        chart.create_text(pad + 2, pad - 9, text="LOSS", font=("Courier New", 6, "bold"), fill=self.RED, anchor="w")

        # عنوان accuracy
        chart.create_text(canvasW - pad, pad - 9, text="ACC%", font=("Courier New", 6, "bold"), fill=self.GREEN, anchor="e")

        # اگر هنوز داده کافی نیست، پیام راهنما نشان می‌دهیم
        if len(self.lossHistory) < 2:
            chart.create_text(canvasW // 2, canvasH // 2, text="training curve will appear here", font=("Courier New", 8), fill=self.TEXT)
            return

        def draw_line(values, color, minVal, maxVal, dash=None):
            # اگر بازه صفر شد، کمی آن را تغییر می‌دهیم تا تقسیم بر صفر رخ ندهد
            if maxVal <= minVal:
                maxVal = minVal + 1e-6

            # نقاط خط داخل این لیست ذخیره می‌شوند
            points = []

            # هر مقدار به مختصات روی نمودار تبدیل می‌شود
            for i, value in enumerate(values):
                x = pad + i / (len(values) - 1) * (canvasW - 2 * pad)
                y = (canvasH - pad) - (value - minVal) / (maxVal - minVal) * (canvasH - 2 * pad)
                points.extend([x, y])

            # تنظیمات خط
            lineArgs = {"fill": color, "width": 2, "smooth": True}

            # اگر خط باید خط‌چین باشد
            if dash:
                lineArgs["dash"] = dash

            # خط رسم می‌شود
            chart.create_line(*points, **lineArgs)

        # تاریخچه‌ها به لیست تبدیل می‌شوند
        lossValues = list(self.lossHistory)
        accValues = list(self.accHistory)

        # خط loss رسم می‌شود
        draw_line(lossValues, self.RED, min(lossValues) * 0.9, max(lossValues) * 1.1)

        # خط accuracy رسم می‌شود
        draw_line(accValues, self.GREEN, 0, 100, dash=(4, 2))


if __name__ == "__main__":
    DigitApp().mainloop()
