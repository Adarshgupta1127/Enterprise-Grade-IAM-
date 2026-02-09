const mongoose= require("mongoose");
const connectToDB=async()=>{
    try{
        await mongoose.connect(
            "mongodb+srv://<db_username>:<db_password>@cluster0.3gwbjl1.mongodb.net/?appName=Cluster0"
        );
        console.log("mongodb is connected successfully!");

    }catch(error){
        console.error("mongodb connection failed",error);
        process.exit(1);
    }
};
module.exports= connectToDB;