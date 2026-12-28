package ir.ac.sharif.selab;

import ir.ac.sharif.selab.domain.Role;
import ir.ac.sharif.selab.repository.AppUserRepository;
import ir.ac.sharif.selab.repository.CourseRepository;
import ir.ac.sharif.selab.service.CourseService;
import ir.ac.sharif.selab.web.dto.CreateCourseRequest;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;

import java.util.UUID;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@EnabledIfEnvironmentVariable(named = "SPRING_DATASOURCE_URL", matches = "jdbc:postgresql:.*")
class PostgresCourseTest {
    @Autowired private JdbcTemplate jdbc;
    @Autowired private AppUserRepository users;
    @Autowired private CourseService courses;
    @Autowired private CourseRepository repository;

    @Test
    void committedCourseCanBeReadFromPostgres() {
        assertThat(jdbc.queryForObject("select version()", String.class)).startsWith("PostgreSQL ");
        var instructor = users.findAll().stream()
                .filter(user -> user.getRole() == Role.INSTRUCTOR)
                .findFirst().orElseThrow();
        String code = "IT" + UUID.randomUUID().toString().substring(0, 8).toUpperCase();
        var created = courses.create(instructor.getId(), new CreateCourseRequest(code, "Integration course"));
        try {
            var stored = courses.get(created.id(), instructor.getId());
            assertThat(stored.code()).isEqualTo(code);
            assertThat(stored.title()).isEqualTo("Integration course");
        } finally {
            repository.deleteById(created.id());
        }
    }
}
