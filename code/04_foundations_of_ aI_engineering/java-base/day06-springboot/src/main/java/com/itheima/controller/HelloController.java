package com.itheima.controller;
import com.itheima.service.HelloService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;


//该注解用来标注该类为接口的处理类
@RestController
public class HelloController {

    @Autowired
    private HelloService helloService;
    //RequestMapping用来标注处理请求的方法, 需要定义接口请求路径
    @RequestMapping("/hello")
    public String sayHello(String name){

        return helloService.sayHello(name);
    }
}