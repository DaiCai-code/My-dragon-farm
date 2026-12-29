package com.itheima.service.impl;

import com.itheima.dao.HelloDao;
import com.itheima.service.HelloService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Service;

@Service
public class HelloServiceImpl implements HelloService {
    @Autowired
    private HelloDao helloDao;
    @Override
    public String sayHello(String name) {
        return helloDao.sayHello(name);
    }
}
