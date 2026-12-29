package com.itheima.controller;


import com.itheima.pojo.User;
import com.itheima.service.UserService;
import com.itheima.service.impl.UserServiceImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
public class UserController {

    @Autowired
    private UserService userService;

    @GetMapping("/user/list")
    public List<User> getUsers(){
        System.out.println("进入controller层,接收到了前端请求~");
        System.out.println("调用service层完成业务逻辑的处理");
        List<User> result = userService.getUsers();
        System.out.println("将service层返回的结果响应给前端");
        return result;
    }
}