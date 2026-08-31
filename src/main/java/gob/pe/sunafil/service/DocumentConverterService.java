package gob.pe.sunafil.service;

import gob.pe.sunafil.dto.ConversionResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestClient;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;

@Service
public class DocumentConverterService {

    private final RestClient restClient;

    public DocumentConverterService(@Value("${python-service.url}") String pythonServiceUrl) {
        this.restClient = RestClient.builder()
                .baseUrl(pythonServiceUrl)
                .build();
    }

    public String convertToMarkdown(MultipartFile file) throws IOException {
        if (file.isEmpty()) {
            throw new IllegalArgumentException("El archivo subido está vacío.");
        }

        ByteArrayResource fileResource = new ByteArrayResource(file.getBytes()) {
            @Override
            public String getFilename() {
                return file.getOriginalFilename() != null ? file.getOriginalFilename() : "document.pdf";
            }
        };

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", fileResource);

        // Deserialización directa al DTO ConversionResponse
        ConversionResponse response = restClient.post()
                .uri("/convert")
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(body)
                .retrieve()
                .body(ConversionResponse.class);

        if (response != null && response.markdown() != null) {
            return response.markdown();
        }

        throw new RuntimeException("No se pudo obtener el texto en Markdown de la respuesta.");
    }
}
