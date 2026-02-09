const http= require('http');
http.createServer(function (req,res){
    res.writeHead(200,{'content-Type':'text/html'});
    const url= req.url;
    if(url=== '/about'){
        res.write('welcome to about us page');
        res.end();
    }
})