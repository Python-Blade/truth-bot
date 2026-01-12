import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"




def login(username, password):


    try:


        response = requests.post(
            f"{API_URL}/token",
            data={"username": username, "password": password}
        )



        if response.status_code == 200:
            return response.json()
        else:
            return None
        


    except requests.exceptions.ConnectionError:
        st.error(f"Could not connect to API at {API_URL}. Is it running?")
        return None



def show_login_page():

    st.title("Login")
    
    with st.form("login_form"):

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit_button = st.form_submit_button("Login")
        
        if submit_button:

            if username and password:
                token_data = login(username, password)



                if token_data:

                    st.session_state["authenticated"] = True
                    st.session_state["token"] = token_data["access_token"]
                    st.success("Logged in successfully!")
                    st.rerun()

                else:

                    st.error("Invalid username or password")
            else:
                st.warning("Please enter both username and password")

def show_home_page():
    st.title("Home Page")
    st.write("Welcome! You are securely logged in.")
    
    if st.button("Get Truth"):

        headers = {"Authorization": f"Bearer {st.session_state['token']}"}

        try:
            response = requests.get(f"{API_URL}/get-truth", headers=headers)

            if response.status_code == 200:
                user_data = response.json()
                st.json(user_data)
            else:
                st.error("Failed to fetch user data. Token might be expired.")


        except Exception as e:
            st.error(f"Error fetching data: {e}")
            
    st.divider()
    
    if st.button("Logout"):

        st.session_state["authenticated"] = False
        st.session_state["token"] = None
        st.rerun()


def main():

    st.set_page_config(page_title="Auth Demo", page_icon="Vx")
    


    if "authenticated" not in st.session_state:

        st.session_state["authenticated"] = False

    if "token" not in st.session_state:

        st.session_state["token"] = None




    if not st.session_state["authenticated"]:
        show_login_page()
    else:
        show_home_page()




if __name__ == "__main__":
    main()
