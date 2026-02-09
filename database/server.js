//run our server 
require("dotenv").config();
import express, { json } from 'express';
import connectToDB from "./Database/db";
const app=express();
//Dotenv is present load .env
const PORT= process.env.PORT||3000;
//connect to our DATABASE
connectToDB();
import mongoose from 'mongoose';
//middleware=> express.json();
app.use(json());
app.listen(PORT,()=>{
    console.log( `Server is now running on port ${PORT}`);
});
//nodemon which file to run , give app.json 
// npm run dev 
// 