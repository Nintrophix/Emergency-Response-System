import customtkinter as ctk
import tkintermapview
import mysql.connector
from tkinter import messagebox

def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="emergency_db"
        )
        return conn
    except Exception as e:
        print(f"Database connection failed: {e}")
        return None

class EmergencyApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Emergency Response System")
        self.geometry("900x600")
        ctk.set_appearance_mode("dark")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.dispatch_lat = 13.0827
        self.dispatch_lon = 80.2707
        self.current_path = None
        self.emergency_marker = None

        self.create_sidebar()
        self.create_map_view()

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
    
        ctk.CTkLabel(self.sidebar, text="ERS Dashboard", font=("Arial", 20, "bold")).pack(pady=20)

        ctk.CTkLabel(self.sidebar, text="Select Emergency Type:").pack(pady=(10, 0))
        self.em_type_var = ctk.StringVar(value="Medical")
        self.em_dropdown = ctk.CTkOptionMenu(self.sidebar, variable=self.em_type_var, 
                                             values=["Medical", "Fire", "Police", "Rescue"])
        self.em_dropdown.pack(pady=10)

        self.btn_report = ctk.CTkButton(self.sidebar, text="1. Click Map to Set GPS", fg_color="gray", state="disabled")
        self.btn_report.pack(pady=10)

        self.btn_save = ctk.CTkButton(self.sidebar, text="2. Report to Database", command=self.save_to_db)
        self.btn_save.pack(pady=10)

        self.btn_route = ctk.CTkButton(self.sidebar, text="3. Find Path & Dispatch", command=self.draw_path)
        self.btn_route.pack(pady=10)

    def create_map_view(self):
        self.map_frame = ctk.CTkFrame(self)
        self.map_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.map_frame.grid_columnconfigure(0, weight=1)
        self.map_frame.grid_rowconfigure(0, weight=1)

        self.map_widget = tkintermapview.TkinterMapView(self.map_frame, corner_radius=10)
        self.map_widget.grid(row=0, column=0, sticky="nsew")

        self.map_widget.set_position(self.dispatch_lat, self.dispatch_lon)
        self.map_widget.set_zoom(13)

        self.map_widget.set_marker(self.dispatch_lat, self.dispatch_lon, text="Dispatch Center", marker_color_circle="blue")

        self.map_widget.add_right_click_menu_command(label="Set Emergency GPS Here", command=self.set_gps_location, pass_coords=True)

    def set_gps_location(self, coords):
        """Simulates grabbing a GPS location by clicking on the map"""
        lat, lon = coords
        
        if self.emergency_marker:
            self.emergency_marker.delete()
            
        if self.current_path:
            self.current_path.delete()

        self.emergency_marker = self.map_widget.set_marker(lat, lon, text="Emergency!", marker_color_circle="red")
        self.btn_report.configure(text=f"GPS: {lat:.4f}, {lon:.4f}")

    def save_to_db(self):
        if not self.emergency_marker:
            messagebox.showwarning("Error", "Please right-click on the map to set the emergency GPS location first!")
            return

        lat, lon = self.emergency_marker.position
        
        em_type = self.em_type_var.get()

        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            sql = "INSERT INTO emergencies (type, latitude, longitude, status) VALUES (%s, %s, %s, %s)"
            val = (em_type, lat, lon, "Active")
            cursor.execute(sql, val)
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"{em_type} Emergency recorded in Database!")
        else:
            messagebox.showerror("DB Error", "Could not connect to the database. Is MySQL running?")

    def draw_path(self):
        """Simulates pathfinding by drawing a direct route from dispatch to the emergency"""
        if not self.emergency_marker:
            messagebox.showwarning("Error", "No emergency location set!")
            return

        em_lat, em_lon = self.emergency_marker.position

        self.current_path = self.map_widget.set_path([
            (self.dispatch_lat, self.dispatch_lon), 
            (em_lat, em_lon)
        ], color="red", width=3)
        
        messagebox.showinfo("Dispatched", "Response team is on the way!")

if __name__ == "__main__":
    app = EmergencyApp()
    app.mainloop()