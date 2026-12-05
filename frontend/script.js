import {showMessage} from "./ui.js";
import {loadStudents,add_data,edit_student,delete_student, resetStudentState} from "./students.js";

const studentTable = document.getElementById("student-table");
const studentForm = document.getElementById("student-form");
const submitButton = document.querySelector("button[type='submit']");
const clearBtn = document.getElementById("clear-btn");


loadStudents(studentTable);

function clearForm(){
    studentForm.reset();
    resetStudentState();
    showMessage("");
    submitButton.textContent = "Add Student";
}

studentForm.addEventListener("submit", function(event) {
    add_data(event, studentForm, studentTable, submitButton);
});

studentTable.addEventListener("click",function(event){
    if(event.target.classList.contains("edit-btn")){
        const studentId = event.target.dataset.id;
        
        edit_student(studentId, studentForm, submitButton);
    }
    if(event.target.classList.contains("delete-btn")){
        const studentId = event.target.dataset.id;
        if(confirm("Are you sure you want to delete this student?")){
            delete_student(studentId, studentTable);
        }
    }
});

clearBtn.addEventListener("click",clearForm);