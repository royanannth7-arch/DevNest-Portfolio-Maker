// ===============================
// DEVNEST JAVASCRIPT
// ===============================

console.log("🪺 DevNest JS Connected!");


// ===============================
// BUTTON CLICK EFFECT
// ===============================

const buttons = document.querySelectorAll("button");

buttons.forEach(button => {

    button.addEventListener("click", function(){

        this.style.transform = "scale(0.95)";

        setTimeout(() => {
            this.style.transform = "scale(1)";
        }, 100);

    });

});


// ===============================
// PASSWORD SHOW / HIDE
// ===============================

function togglePassword(){

    const password = document.getElementById("password");

    if(password){

        if(password.type === "password"){
            password.type = "text";
        }
        else{
            password.type = "password";
        }

    }

}


// ===============================
// FORM VALIDATION
// ===============================

const forms = document.querySelectorAll("form");


forms.forEach(form => {

    form.addEventListener("submit", function(event){

        const inputs = form.querySelectorAll("input");

        let empty = false;


        inputs.forEach(input => {

            if(input.value.trim() === ""){
                empty = true;
            }

        });


        if(empty){

            event.preventDefault();

            alert("⚠️ Please fill all fields!");

        }

    });

});


// ===============================
// DEVNEST START MESSAGE
// ===============================

window.addEventListener("load", () => {

    console.log("🚀 DevNest is ready!");

});
// ===============================
// DEVNEST SIGNUP JAVASCRIPT
// ===============================

console.log("🪺 DevNest JS Loaded!");


// ===============================
// SIGNUP FUNCTION
// ===============================

function signup(){

    let username = document.getElementById("username").value;
    let email = document.getElementById("email").value;
    let password = document.getElementById("password").value;
    let confirmPassword = document.getElementById("confirmPassword").value;


    if(username === "" || email === "" || password === ""){

        alert("⚠️ Please fill all fields!");
        return;

    }


    if(password !== confirmPassword){

        alert("⚠️ Passwords do not match!");
        return;

    }



    fetch("/signup",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            username:username,
            email:email,
            password:password

        })

    })


    .then(response => response.json())


    .then(data => {


        if(data.message){

            alert("✅ Account created!");

            window.location.href="/login";

        }

        else{

            alert("❌ " + data.error);

        }


    });


}
// ===============================
// DEVNEST HOME PAGE JS
// ===============================

console.log("🪺 DevNest Home Loaded");


// Login button

const loginBtn = document.getElementById("loginBtn");

if(loginBtn){

    loginBtn.onclick = function(){

        window.location.href = "/login";

    };

}


// Create portfolio button

const portfolioBtn = document.getElementById("portfolioBtn");

if(portfolioBtn){

    portfolioBtn.onclick = function(){

        alert("🚀 Portfolio Builder Coming Soon!");

    };

}


// ===============================
// START BUILDING BUTTON
// ===============================

const startBtn = document.getElementById("startBtn");

if(startBtn){

    startBtn.onclick = function(){

        // User is logged in
        if(document.querySelector(".nav-buttons h3")){

            window.location.href = "/builder";

        }

        // User is not logged in
        else{

            window.location.href = "/login";

        }

    };

}
// ===============================
// CREATE ACCOUNT BUTTON
// ===============================

const signupBtn = document.getElementById("signupBtn");

if(signupBtn){

    signupBtn.onclick = function(){

        window.location.href = "/signup";

    };

}
// ===============================
// LOGIN FUNCTION
// ===============================

function login(){

    let email =
    document.getElementById("loginEmail").value;


    let password =
    document.getElementById("loginPassword").value;



    if(email === "" || password === ""){

        alert("⚠️ Fill all fields!");
        return;

    }

console.log("Sending login:", email, password);

    fetch("/login",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            email:email,
            password:password

        })

    })


    .then(response => response.json())


    .then(data => {


        if(data.message){

        alert("✅ Login successful!");

window.location.href="/";

            // dashboard later
            // window.location.href="/dashboard";

        }

        else{

            alert("❌ " + data.error);

        }


    });


}