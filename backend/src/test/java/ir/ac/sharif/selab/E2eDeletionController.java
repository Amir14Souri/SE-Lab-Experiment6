package ir.ac.sharif.selab;

import ir.ac.sharif.selab.service.DemoUserResolver;
import ir.ac.sharif.selab.web.NotFoundException;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@Profile("e2e")
@RestController
class E2eDeletionController {
    private final JdbcTemplate jdbc;
    private final DemoUserResolver users;

    E2eDeletionController(JdbcTemplate jdbc, DemoUserResolver users) {
        this.jdbc = jdbc;
        this.users = users;
    }

    @DeleteMapping("/api/submissions/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void delete(@PathVariable Long id, @RequestHeader("X-Demo-User-Id") Long userId) {
        var student = users.requireStudent(userId);
        int deleted = jdbc.update(
                "delete from submissions where id = ? and student_id = ? and grade is null",
                id, student.getId());
        if (deleted != 1) {
            throw new NotFoundException("پاسخ قابل حذف یافت نشد");
        }
    }
}
