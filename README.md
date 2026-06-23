# Three-Digit MLP Recognizer

A simple graphical application for recognizing three-digit numbers using a Multi-Layer Perceptron implemented with NumPy.

This exercise demonstrates how a basic neural network can be trained to recognize pixel-based digit patterns. Each three-digit number is converted into a synthetic pixel image, and the neural network predicts the hundreds, tens, and units digits separately.

## Overview

The program generates artificial pixel images for numbers from `000` to `999`.
Each number is represented as a `20 × 60` image, made from three `20 × 20` digit images placed side by side.

The model is a simple MLP trained from scratch using NumPy. It uses three separate output heads:

* one output for the hundreds digit
* one output for the tens digit
* one output for the units digit

This turns the problem into three 10-class classification tasks instead of one 1000-class classification task.

## Features

* Graphical user interface built with Tkinter
* Synthetic pixel-based digit generation
* Three-digit number preview
* Random number selection
* Configurable training settings
* Live loss and accuracy display
* Training progress bar
* Training curve visualization
* Digit-level confidence scores
* Step-by-step user workflow

## Project Structure

```text
tasks
|
|-- task.py
|-- guide.png
```

## Requirements

Python version used for this exercise:

```text
Python 3.11
```

Required Python packages:

```bash
pip install numpy pillow
```

The program also uses `tkinter`, which is usually included with standard Python installations.

On some Linux systems, if Tkinter is missing, install it with:

```bash
sudo apt install python3-tk
```

## Important Note

The file `guide.png` must be placed next to `task.py`, because the program displays this guide image when the application starts.

If `guide.png` is missing, the application may fail to open correctly.

## How to Run

Open a terminal inside the `tasks` folder and run:

```bash
python task.py
```

After running the program, a window titled:

```text
3-Digit MLP Recognizer — Step by Step
```

will open.

## How to Use

### Step 1 — Select a 3-Digit Number

Use the digit selectors to choose the number:

* `HUNDREDS`
* `TENS`
* `UNITS`

You can also click:

```text
RANDOM
```

to generate a random number, or:

```text
CLEAR
```

to reset the number to `000`.

The selected number is displayed in the pixel preview section:

```text
PIXEL PREVIEW — what the MLP sees
```

This preview shows the exact pixel-based input that is passed to the neural network.

### Step 2 — Configure Training

The training settings section contains:

* `EPOCHS`
* `LR`
* `SAMPLES/CLS`

`EPOCHS` controls how many times the network trains over the generated dataset.

`LR` is the learning rate.

`SAMPLES/CLS` controls how many training samples are generated for each number.

### Step 3 — Train the Network

Click:

```text
STEP 3 — TRAIN NETWORK
```

The program then generates the training data and trains the MLP.

During training, the interface shows:

* training progress
* loss
* 3-digit accuracy
* current epoch
* training curves

### Step 4 — Recognize the Number

After training is complete, click:

```text
STEP 4 — RECOGNIZE
```

The program predicts the selected three-digit number.

If the prediction is correct, the program displays:

```text
CORRECT
```

If the prediction is incorrect, the actual number is also shown.

The `DIGIT CONFIDENCE` section displays the predicted digit and confidence score for each part of the number:

* hundreds
* tens
* units

## Output

This program does not save output files.

All results are displayed inside the GUI, including:

* predicted number
* correctness status
* loss
* accuracy
* training curves
* confidence scores

## Technologies Used

* Python
* NumPy
* Tkinter
* Pillow

## Educational Purpose

This project is designed as a learning exercise for understanding:

* pixel-based data representation
* MLP architecture
* ReLU activation
* Softmax classification
* cross-entropy loss
* manual backpropagation
* GUI-based model interaction

## License

This project is provided for educational purposes.
