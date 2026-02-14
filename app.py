import streamlit as st

def main():
    st.set_page_config(page_title="Simple Calculator", layout="centered")
    st.title("🧮 Streamlit Calculator")
    st.write("Perform basic arithmetic operations.")

    # ================= INPUTS =================
    num1 = st.number_input("Enter first number", value=0.0)
    num2 = st.number_input("Enter second number", value=0.0)

    operation = st.selectbox("Select Operation", ["Add", "Subtract", "Multiply", "Divide"])

    # ================= CALCULATION =================
    result = None
    if st.button("Compute"):
        if operation == "Add":
            result = num1 + num2
        elif operation == "Subtract":
            result = num1 - num2
        elif operation == "Multiply":
            result = num1 * num2
        elif operation == "Divide":
            if num2 != 0:
                result = num1 / num2
            else:
                st.error("Division by zero is not allowed.")

        if result is not None:
            st.success(f"Result: {result}")

    # ================= FOOTER =================
    st.markdown("---")
    st.caption("Streamlit Simple Calculator Example")

if __name__ == "__main__":
    main()