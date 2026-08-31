package gob.pe.sunafil.controller;

import gob.pe.sunafil.service.DocumentConverterService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;


@RestController
@RequestMapping("/api/v1/documents")
@RequiredArgsConstructor
public class DocumentConverterController {

    private final DocumentConverterService documentConverterService;

    @PostMapping(
            value = "/convert-to-markdown",
            consumes = MediaType.MULTIPART_FORM_DATA_VALUE,
            produces = MediaType.TEXT_PLAIN_VALUE + ";charset=UTF-8"
    )
    public ResponseEntity<String> convertDocumentToMarkdown(@RequestParam("file") MultipartFile file) {
        try {
            String markdown = documentConverterService.convertToMarkdown(file);
            return ResponseEntity.ok(markdown);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body("Error de validación: " + e.getMessage());
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body("Error al procesar el archivo: " + e.getMessage());
        }
    }

}
