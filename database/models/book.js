const mongoose= require('mongoose');
const bookSchema= new mongoose.Schema({
    title:{
        type:String,
        required: [true,'Book title is required'],
        trim:true,
        maLength:[100 , 'Book title can not be more than 100 characters']
        required:[true,'publication year is required'],
        mind:[1000,'Year must be atleast 1000'],
        max:[new Date()]
    }
})

module.exports= mongoose.model("book",BookSchema);


