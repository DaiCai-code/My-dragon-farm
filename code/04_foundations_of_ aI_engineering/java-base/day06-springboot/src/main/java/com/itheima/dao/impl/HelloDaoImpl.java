package com.itheima.dao.impl;
import com.itheima.dao.HelloDao;
import org.springframework.stereotype.Component;
import org.springframework.stereotype.Repository;

@Repository
public class HelloDaoImpl implements HelloDao {
    @Override
    public String sayHello(String name) {
        return "Hello " + name;
    }
}
