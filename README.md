# ⚙️ Force Resultant Solver — Dynamic FBD GUI

A Python-based GUI application that dynamically solves force systems and visualizes the **Free Body Diagram (FBD)** in real time.

---

## 🚀 Features

* Interactive GUI built using Tkinter
* Real-time Free Body Diagram rendering
* Automatic calculation of:

  * Horizontal component (Fx)
  * Vertical component (Fy)
  * Spring force (Fₐ)
  * Resultant force (R)
* Smart input validation with:

  * Error handling
  * Physical warnings (edge cases like 0°, 90°)
* Clean visual representation with labeled vectors and components

---

## 🧠 Problem Solved

Given:

* A force **F** acting along a bar at angle **θ**

The program computes:

* **Fs** such that horizontal equilibrium is maintained
* **R** as the vertical resultant

---

## 🖥️ How to Run

```bash
python main.py
```

No external libraries required.

---

## 📸 Preview

![FBD Screenshot](assets/screenshot.png)


---

## 🛠️ Tech Used

* Python
* Tkinter (GUI)
* Math module

---

## 💡 Highlights

* Handles all angle inputs (including negative and >360°)
* Dynamic scaling for visualization
* Clean vector-based drawing system
* Responsive UI with real-time updates

---

## 📌 Future Improvements

* Add animation for force changes
* Export diagram as image
* Add multiple force systems

---

## 👤 Author

Suhani V N

---
