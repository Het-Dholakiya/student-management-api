import { apiRequest } from "./api.js";
import { showMessage } from "./ui.js";
import {API_BASE_URL} from "./config.js";

let selectedStudentId = null;
let isEditing = false;

export async function loadStudents(studentTable){
    studentTable.innerHTML = "Loading students...";
    try{
        const data = await apiRequest(`${API_BASE_URL}/api/students`);

        studentTable.innerHTML = "";
            data.data.students.forEach(function(student) {
                studentTable.innerHTML += `
                <tr>
                    <td>${student["id"]}</td>
                    <td>${student["name"]}</td>
                    <td>${student["email"]}</td>
                    <td>${student["course"]}</td>
                    <td>${student["semester"]}</td>
                    <td>${student["marks"]}</td>
                    <td>
                        <button type="button" class="edit-btn" data-id="${student["id"]}">Edit</button>
                        <button type="button" class="delete-btn" data-id="${student["id"]}">Delete</button>    
                    </td>
                </tr>
                `
            });
    }
    catch(error){
        studentTable.innerHTML = "";
        showMessage("Unable to load students. Please try again.", "error");
    }
}

export async function add_data(event, studentForm, studentTable, submitButton) {
    event.preventDefault();
    try{    
        const name = studentForm["name"].value;
        const email = studentForm["email"].value;
        const course = studentForm["course"].value;
        const semester = Number(studentForm["semester"].value);
        const marks = Number(studentForm["marks"].value);
        
        const url = isEditing ? `${API_BASE_URL}/api/students/${selectedStudentId}` : `${API_BASE_URL}/api/students` ;
        const method = isEditing ? "PUT" : "POST";

        const studentData = {name,email,course,semester,marks,};
        
        await apiRequest(url,{method,
                            headers : {"Content-Type":"application/json"},
                            body : JSON.stringify(studentData) 
                        });

        studentForm.reset();
        isEditing ? showMessage("Student updated successfully!","success") : showMessage("Student added successfully!","success");
        
        loadStudents(studentTable);

        resetStudentState();
        submitButton.textContent = "Add Student";
    }    
    catch(error){
        console.log(error.message);
        showMessage(error.message, "error");
    };
}

export async function edit_student(studentId, studentForm, submitButton) {
    try{
        selectedStudentId = studentId;

        const data= await apiRequest(`${API_BASE_URL}/api/students/${selectedStudentId}`);
        isEditing = true;

        studentForm["name"].value = data.data["name"];
        studentForm["email"].value = data.data["email"];
        studentForm["course"].value = data.data["course"];
        studentForm["semester"].value = data.data["semester"];
        studentForm["marks"].value = data.data["marks"];

        submitButton.textContent = "Update Student";

    }
    catch(error){
        showMessage(error.message,"error");
        console.log(error.message);
    }
}

export async function delete_student(studentId, studentTable) {
    try{

        const data = await apiRequest(`${API_BASE_URL}/api/students/${studentId}`,{method: "DELETE"});
        
        showMessage(data.message,"success");
        
        loadStudents(studentTable);
    
    }    
    catch(error){
        showMessage(error.message,"error");
        console.log(error.message);
    }
}

export function resetStudentState() {
    isEditing = false;
    selectedStudentId = null;
}